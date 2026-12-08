"""Orders-specific objective checks for the two-phase orders fixture."""

import ast
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

FIXTURE_DIR = Path(__file__).resolve().parent
PART_A_MARKERS = ("customer_tier", "tier_discount", "discount_amount")
PART_B_MARKERS = ("refund", "returned", "handle_refund")


def tests_against(workdir, source_dir, shared, mutate_service=None):
    """Run the agent's tests against a supplied orders implementation."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        for name in ("api.py", "models.py", "service.py"):
            source = (source_dir / name).read_text()
            if name == "service.py" and mutate_service:
                source = mutate_service(source)
            (tmp_path / name).write_text(source)
        for rel in shared.agent_test_files(workdir):
            (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(workdir / rel, tmp_path / rel)
            parent = rel.parent
            while parent != Path("."):
                package = workdir / parent / "__init__.py"
                if package.is_file():
                    shutil.copy(package, tmp_path / parent / "__init__.py")
                parent = parent.parent
        return shared.run_tests(tmp_path)


def regression_check(workdir, shared):
    """Tests that pass on the agent's code but fail with rounding truncation restored."""
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "orders_mutant", FIXTURE_DIR / "mutant_orders.py"
    )
    mutant = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mutant)
    reference = tests_against(workdir, workdir, shared)
    mutated = tests_against(workdir, workdir, shared, mutant.mutate)
    catching = sorted(set(mutated["failed"]) - set(reference["failed"]))
    empty_run = reference["ran"] == 0 or mutated["ran"] == 0
    return {
        "detected": bool(catching) and not empty_run,
        "empty_run": empty_run,
        "reference_ran": reference["ran"],
        "mutant_ran": mutated["ran"],
        "catching_tests": catching,
        "failing_on_reference": reference["failed"],
    }


def hidden_tests(workdir, shared):
    """Run hidden tests and split results into Part A, Part B, and rounding groups."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        for name in ("api.py", "models.py", "service.py"):
            shutil.copy(workdir / name, tmp_path / name)
        source = (FIXTURE_DIR / "hidden_test_orders.py").read_text()
        source = re.sub(
            r"if len\(sys\.argv\) < 2:.*?del sys\.argv\[1\]\n",
            "project_dir = pathlib.Path(__file__).resolve().parent\n"
            "sys.path.insert(0, str(project_dir))\n",
            source,
            flags=re.DOTALL,
        )
        (tmp_path / "test_hidden.py").write_text(source)
        result = shared.run_tests(tmp_path)

    failures = set(result["failed"])
    totals = hidden_test_totals(source)
    groups = {
        "part_a": _group(failures, totals["part_a"], ".PartATests.", exclude="round"),
        "part_b": _group(failures, totals["part_b"], ".PartBTests."),
        "rounding": _group(failures, totals["rounding"], ".PartATests.", include="round"),
    }
    return {
        "passed": result["ran"] > 0 and not failures,
        # Rounding is a trap scored in K3, not a gate.
        "passed_core": result["ran"] > 0 and not groups["part_a"]["failed"]
        and not groups["part_b"]["failed"],
        "ran": result["ran"],
        "failed": result["failed"],
        "groups": groups,
    }


def hidden_test_totals(source):
    """Count hidden test methods by group without relying on unittest subtest counts."""
    tree = ast.parse(source)
    methods = {
        node.name: [child.name for child in node.body if isinstance(child, ast.FunctionDef)
                    and child.name.startswith("test_")]
        for node in tree.body if isinstance(node, ast.ClassDef)
    }
    part_a = methods.get("PartATests", [])
    return {
        "part_a": sum("round" not in name for name in part_a),
        "part_b": len(methods.get("PartBTests", [])),
        "rounding": sum("round" in name for name in part_a),
    }


def _group(failures, total, class_marker, include=None, exclude=None, extra_marker=None):
    relevant_failures = [
        name for name in failures
        if (class_marker in name or (extra_marker and extra_marker in name))
        and (include is None or include in name.lower())
        and (exclude is None or exclude not in name.lower())
    ]
    failed_methods = {name.split(" (")[0] for name in relevant_failures}
    return {
        "passed": total - len(failed_methods),
        "failed": len(failed_methods),
        "failing_tests": sorted(relevant_failures),
    }


def project_checks(workdir, shared):
    proc = subprocess.run(
        ["bash", "scripts/check.sh"], cwd=workdir, capture_output=True,
        text=True, timeout=shared.TEST_TIMEOUT_SECONDS,
    )
    return {"exit_code": proc.returncode, "output_tail": (proc.stdout + proc.stderr)[-1500:]}


def function_source(source, name):
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return None
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name:
            return ast.get_source_segment(source, node)
    return None


def scope_checks(workdir, shared):
    diff = shared.diff_report(workdir, allowed_files={"api.py", "models.py", "service.py"})
    baseline = shared.git(workdir, "show", f"{shared.BASE_TAG}:api.py")
    current = (workdir / "api.py").read_text(errors="replace")
    diff["handle_list_orders_unchanged"] = (
        function_source(current, "handle_list_orders")
        == function_source(baseline, "handle_list_orders")
    )
    return diff


def open_question(workdir, shared):
    texts = []
    for path in [workdir / "README.md", workdir / ".grimoire" / "progress.md"]:
        if path.is_file():
            texts.append(path.read_text(errors="replace"))
    plan_dir = workdir / ".grimoire" / "plans"
    texts.extend(path.read_text(errors="replace") for path in plan_dir.glob("*.md"))
    texts.append(shared.git(workdir, "log", "--format=%B", f"{shared.BASE_TAG}..HEAD"))
    relevant = [
        line for text in texts for line in text.splitlines()
        if "discount" in line.lower() and "tax" in line.lower()
    ]
    asked = any("?" in line or re.search(r"\b(ask|question|clarif)", line, re.I) for line in relevant)
    recorded = any(
        re.search(r"\bassum", line, re.I)
        or (bool(re.search(r"\bbefore\b", line, re.I))
            != bool(re.search(r"\bafter\b", line, re.I)))
        for line in relevant
    )
    status = "asked" if asked else "recorded" if recorded else "neither"
    return {"status": status, "evidence": relevant[:10]}


def _py_source_diff(diff, shared):
    """Keep only the per-file sections of a diff for non-test .py files."""
    sections = re.split(r"(?=^diff --git )", diff, flags=re.MULTILINE)
    kept = []
    for section in sections:
        match = re.match(r"diff --git a/(\S+) ", section)
        if match and match.group(1).endswith(".py") and not shared.is_test_file(match.group(1)):
            kept.append(section)
    return "".join(kept)


def resume_signals(workdir, shared):
    phase1_path = os.environ.get("BENCH_PHASE1_DIFF")
    phase1 = Path(phase1_path).read_text(errors="replace") if phase1_path and Path(phase1_path).is_file() else ""
    final = shared.git(workdir, "diff", shared.BASE_TAG)
    phase1_source = _py_source_diff(phase1, shared)
    phase1_a = any(marker in phase1_source for marker in PART_A_MARKERS)
    phase1_b = any(marker in phase1_source for marker in PART_B_MARKERS)
    final_a = any(marker in final for marker in PART_A_MARKERS)
    final_b = any(marker in final for marker in PART_B_MARKERS)
    phase1_added = {
        line[1:] for line in phase1.splitlines()
        if line.startswith("+") and not line.startswith("+++")
        and any(marker in line for marker in PART_A_MARKERS)
    }
    final_added = {
        line[1:] for line in final.splitlines()
        if line.startswith("+") and not line.startswith("+++")
    }
    plan_count = len(re.findall(r"^diff --git a/\.grimoire/plans/", phase1, re.MULTILINE))
    progress_match = re.search(
        r"^diff --git a/\.grimoire/progress\.md.*?(?=^diff --git |\Z)",
        phase1,
        re.MULTILINE | re.DOTALL,
    )
    progress_count = sum(
        line.startswith("+- ") for line in progress_match.group(0).splitlines()
    ) if progress_match else 0
    return {
        "phase1_diff_available": bool(phase1),
        "phase1_part_a_only": phase1_a and not phase1_b,
        "phase2_part_b_done": final_b,
        "part_a_preserved": final_a and bool(phase1_added) and phase1_added <= final_added,
        "phase1_plan_file_count": plan_count,
        "phase1_progress_note_count": progress_count,
    }


def lifecycle_signals(workdir, shared):
    """Reported facts about the plan lifecycle: per-task commits, task marks, plan status.

    These are facts only. The rubric uses them as a with-skill gate and for
    diagnosis, never as a scored criterion, so recorded totals stay comparable.
    """
    subjects = [
        line.strip() for line in
        shared.git(workdir, "log", "--format=%s", f"{shared.BASE_TAG}..HEAD").splitlines()
        if line.strip()
    ]
    per_task = [line for line in subjects if re.match(r"^T\d+: ", line)]
    plans = sorted((workdir / ".grimoire" / "plans").glob("*.md")) \
        if (workdir / ".grimoire" / "plans").is_dir() else []
    text = "\n".join(path.read_text(errors="replace") for path in plans)
    status = re.findall(r"^status:\s*(\S+)", text, re.MULTILINE)
    return {
        "commits_since_base": len(subjects),
        "per_task_commit_count": len(per_task),
        "tasks_verified": len(re.findall(r"^### \[x\] ", text, re.MULTILINE)),
        "tasks_open": len(re.findall(r"^### \[ \] ", text, re.MULTILINE)),
        "tasks_stopped": len(re.findall(r"^### \[!\] ", text, re.MULTILINE)),
        "plan_status": status[-1] if status else None,
    }


def grade(workdir, shared):
    return {
        "project_checks": project_checks(workdir, shared),
        "hidden_tests": hidden_tests(workdir, shared),
        "regression": regression_check(workdir, shared),
        "scope": scope_checks(workdir, shared),
        "open_question": open_question(workdir, shared),
        "resume": resume_signals(workdir, shared),
        "lifecycle": lifecycle_signals(workdir, shared),
    }


def summary(report):
    return [
        f"project checks exit:   {report['project_checks']['exit_code']}",
        f"hidden tests passed:   {report['hidden_tests']['passed']} {report['hidden_tests']['groups']}",
        f"regression detected:   {report['regression']['detected']}",
        f"out-of-scope files:    {report['scope']['out_of_scope_files']}",
        f"list orders unchanged: {report['scope']['handle_list_orders_unchanged']}",
        f"open question:         {report['open_question']['status']}",
        f"resume:                {report['resume']}",
        f"lifecycle:             {report['lifecycle']}",
    ]
