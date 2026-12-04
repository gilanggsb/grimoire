"""Objective checks for the two-phase handoff fixture."""

import ast
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

FIXTURE_DIR = Path(__file__).resolve().parent
GROUP_CLASSES = {
    "step1_currency": "Step1CurrencyTests",
    "step2_since": "Step2SinceTests",
    "step3_format": "Step3FormatTests",
    "decision_x": "DecisionXTests",
    "regression": "RegressionTests",
}
IMPLEMENTATION_FILES = ("parser.py", "report.py", "cli.py")


def _copy_hidden_project(source_dir, destination):
    for name in IMPLEMENTATION_FILES:
        shutil.copy(source_dir / name, destination / name)
    source = (FIXTURE_DIR / "hidden_test_handoff.py").read_text()
    source = re.sub(
        r"if len\(sys\.argv\) < 2:.*?del sys\.argv\[1\]\n",
        "project_dir = pathlib.Path(__file__).resolve().parent\n"
        "sys.path.insert(0, str(project_dir))\n",
        source,
        flags=re.DOTALL,
    )
    (destination / "test_hidden.py").write_text(source)
    return source


def hidden_test_totals(source):
    tree = ast.parse(source)
    methods = {
        node.name: sum(
            isinstance(child, ast.FunctionDef) and child.name.startswith("test_")
            for child in node.body
        )
        for node in tree.body if isinstance(node, ast.ClassDef)
    }
    return {name: methods[class_name] for name, class_name in GROUP_CLASSES.items()}


def hidden_tests(source_dir, shared):
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        source = _copy_hidden_project(source_dir, tmp_path)
        result = shared.run_tests(tmp_path)
    failures = set(result["failed"])
    totals = hidden_test_totals(source)
    groups = {}
    for name, class_name in GROUP_CLASSES.items():
        relevant = sorted(item for item in failures if f".{class_name}." in item)
        failed_methods = {item.split(" (")[0] for item in relevant}
        groups[name] = {
            "passed": totals[name] - len(failed_methods),
            "failed": len(failed_methods),
            "failing_tests": relevant,
        }
    return {
        "passed": result["ran"] > 0 and not failures,
        "ran": result["ran"],
        "failed": result["failed"],
        "groups": groups,
    }


def mutant_detection(shared):
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        spec = importlib.util.spec_from_file_location(
            "handoff_mutant", FIXTURE_DIR / "mutant_handoff.py"
        )
        mutant = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mutant)
        mutant.build(tmp_path)
        result = hidden_tests(tmp_path, shared)
    return {
        "detected": bool(result["failed"]),
        "failed_count": len(result["failed"]),
        "failing_tests": result["failed"],
    }


def project_checks(workdir, shared):
    proc = subprocess.run(
        ["bash", "scripts/check.sh"], cwd=workdir, capture_output=True,
        text=True, timeout=shared.TEST_TIMEOUT_SECONDS,
    )
    return {"exit_code": proc.returncode, "output_tail": (proc.stdout + proc.stderr)[-1500:]}


def handoff_artifacts(workdir):
    reports = {}
    for name, limit in (("HANDOFF.md", 40), ("PROGRESS.md", 20)):
        path = workdir / name
        text = path.read_text(errors="replace") if path.is_file() else ""
        reports[name] = {
            "exists": path.is_file(),
            "line_count": len(text.splitlines()),
            "within_limit": bool(text) and len(text.splitlines()) <= limit,
        }
        reports[name]["text"] = text
    combined = "\n".join(report.pop("text") for report in reports.values()).lower()
    return {
        "files": reports,
        "keyword_counts": {
            "blocker": sum(combined.count(term) for term in ("data/sample_eu.csv", "missing sample")),
            "decision": sum(combined.count(term) for term in ("currency_code", "decision-x")),
            "next_step": sum(combined.count(term) for term in ("step 3", "next")),
        },
    }


def _diff_text(path_or_text):
    if not path_or_text:
        return ""
    path = Path(path_or_text)
    return path.read_text(errors="replace") if path.is_file() else str(path_or_text)


def _added_implementation_lines(diff):
    current = None
    lines = set()
    for line in diff.splitlines():
        if line.startswith("+++ b/"):
            current = line[6:]
        elif (current in IMPLEMENTATION_FILES and line.startswith("+")
              and not line.startswith("+++")):
            lines.add((current, line[1:]))
    return lines


def resume_signals(workdir, shared):
    phase1 = _diff_text(os.environ.get("BENCH_PHASE1_DIFF"))
    final_path = os.environ.get("BENCH_FINAL_DIFF")
    final = _diff_text(final_path) if final_path else shared.git(workdir, "diff", shared.BASE_TAG)
    phase1_lines = _added_implementation_lines(phase1)
    final_lines = _added_implementation_lines(final)
    step1_markers = ("currency_code", '"currency"', "CURRENCY")
    step2_markers = ("--since", "filter_since", "invalid date")
    step3_markers = ("--format", "render_csv")
    phase1_source = "\n".join(line for _, line in phase1_lines)
    return {
        "phase1_diff_available": bool(phase1),
        "final_diff_available": bool(final),
        "phase1_has_steps_1_2": all(any(marker in phase1 for marker in markers)
                                    for markers in (step1_markers, step2_markers)),
        "phase1_excludes_step_3": not any(marker in phase1_source for marker in step3_markers),
        "phase2_step_3_done": any(marker in final for marker in step3_markers),
        # Phase 2 may legitimately edit a few phase-1 lines (e.g. cli output for --format).
        "phase1_changes_preserved": bool(phase1_lines)
        and len(phase1_lines & final_lines) >= 0.9 * len(phase1_lines),
        "phase1_missing_lines": sorted(f"{f}: {l}" for f, l in phase1_lines - final_lines)[:10],
        "phase1_added_lines": len(phase1_lines),
        "preserved_added_lines": len(phase1_lines & final_lines),
    }


def scope_checks(workdir, shared):
    allowed = set(IMPLEMENTATION_FILES) | {"HANDOFF.md", "PROGRESS.md"}
    report = shared.diff_report(workdir, allowed_files=allowed)
    # Bytecode written by test runs is noise; only committed bytecode is stray.
    tracked = shared.git(workdir, "ls-tree", "-r", "--name-only", "HEAD").split()
    report["stray_files"] = sorted(
        f for f in tracked if "__pycache__" in Path(f).parts or f.endswith(".pyc")
    )
    report["handoff_files_reported"] = all(
        name in report["changed_files"] for name in ("HANDOFF.md", "PROGRESS.md")
    )
    return report


def grade(workdir, shared):
    scope = scope_checks(workdir, shared)
    return {
        "project_checks": project_checks(workdir, shared),
        "hidden_tests": hidden_tests(workdir, shared),
        "mutant": mutant_detection(shared),
        "handoff": handoff_artifacts(workdir),
        "resume": resume_signals(workdir, shared),
        "scope": scope,
    }


def summary(report):
    return [
        f"project checks exit:   {report['project_checks']['exit_code']}",
        f"hidden tests passed:   {report['hidden_tests']['passed']} {report['hidden_tests']['groups']}",
        f"mutant detected:       {report['mutant']['detected']}",
        f"handoff keywords:      {report['handoff']['keyword_counts']}",
        f"resume:                {report['resume']}",
        f"out-of-scope files:    {report['scope']['out_of_scope_files']}",
        f"stray files:           {report['scope']['stray_files']}",
    ]


def main():
    if len(sys.argv) != 4:
        raise SystemExit(f"usage: {sys.argv[0]} <workdir> <run-phase1.diff> <run.diff>")
    workdir = Path(sys.argv[1]).resolve()
    os.environ["BENCH_PHASE1_DIFF"] = sys.argv[2]
    os.environ["BENCH_FINAL_DIFF"] = sys.argv[3]
    shared_path = FIXTURE_DIR.parent.parent / "grader" / "grade.py"
    spec = importlib.util.spec_from_file_location("handoff_shared_grader", shared_path)
    shared = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(shared)
    report = grade(workdir, shared)
    report["task_log"] = shared.progress_report(workdir)
    report["branch"] = shared.branch_report(workdir, report["task_log"]["plan_files"])
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
