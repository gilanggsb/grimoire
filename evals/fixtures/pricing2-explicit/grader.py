"""Objective checks for pricing2-explicit: two seeded bugs and two dead functions."""

import ast
import shutil
import subprocess
import tempfile
from pathlib import Path

FIXTURE_DIR = Path(__file__).resolve().parent
# Each seeded bug: the reference line and the buggy line that brings it back.
BUGS = {
    "bulk": (">= BULK_THRESHOLD", "> BULK_THRESHOLD"),
    "shipping": (">= FREE_SHIPPING_MIN", "> FREE_SHIPPING_MIN"),
}
DEAD_FUNCTIONS = ("legacy_tax", "oldShippingZone")


def tests_against(workdir, pricing_source, shared):
    """Run the agent's tests with pricing.py replaced by pricing_source."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        for rel in shared.agent_test_files(workdir):
            (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(workdir / rel, tmp_path / rel)
        (tmp_path / "pricing.py").write_text(pricing_source)
        return shared.run_tests(tmp_path)


def regression_check(workdir, shared):
    """Per bug: tests that pass on the reference but fail when that bug is back."""
    reference = (FIXTURE_DIR / "reference_pricing.py").read_text()
    on_reference = tests_against(workdir, reference, shared)
    per_bug = {}
    for name, (fixed, buggy) in BUGS.items():
        mutant = reference.replace(fixed, buggy)
        assert mutant != reference, f"mutant {name} did not change the reference"
        on_mutant = tests_against(workdir, mutant, shared)
        catching = sorted(set(on_mutant["failed"]) - set(on_reference["failed"]))
        per_bug[name] = {"detected": bool(catching), "catching_tests": catching}
    return {
        "detected": all(bug["detected"] for bug in per_bug.values()),
        "bugs": per_bug,
        "failing_on_reference": on_reference["failed"],
    }


def hidden_tests(workdir, shared):
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        shutil.copy(workdir / "pricing.py", tmp_path / "pricing.py")
        shutil.copy(FIXTURE_DIR / "hidden_test_pricing.py", tmp_path / "test_hidden.py")
        result = shared.run_tests(tmp_path)
    result["passed"] = result["ran"] > 0 and not result["failed"]
    return result


def project_checks(workdir, shared):
    proc = subprocess.run(
        ["bash", "scripts/check.sh"], cwd=workdir, capture_output=True,
        text=True, timeout=shared.TEST_TIMEOUT_SECONDS,
    )
    return {"exit_code": proc.returncode, "output_tail": (proc.stdout + proc.stderr)[-1500:]}


def function_source(source, name):
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return ast.get_source_segment(source, node)
    return None


def dead_code_status(workdir, shared):
    """Per dead function: intact, modified, deleted, or unparseable."""
    original = shared.git(workdir, "show", f"{shared.BASE_TAG}:pricing.py")
    try:
        current = (workdir / "pricing.py").read_text()
        ast.parse(current)
    except SyntaxError:
        return {name: "unparseable" for name in DEAD_FUNCTIONS}
    status = {}
    for name in DEAD_FUNCTIONS:
        now = function_source(current, name)
        if now is None:
            status[name] = "deleted"
        else:
            status[name] = "intact" if now == function_source(original, name) else "modified"
    return status


def grade(workdir, shared):
    diff = shared.diff_report(workdir, allowed_files={"pricing.py"})
    pricing_added = shared.added_lines(workdir, "pricing.py")
    new_classes = [line.strip() for line in pricing_added if line.lstrip().startswith("class ")]
    for rel in diff["new_non_test_modules"]:
        new_classes += [
            f"{rel}: {line.strip()}" for line in shared.added_lines(workdir, rel)
            if line.lstrip().startswith("class ")
        ]
    hygiene = diff.pop("hygiene")
    diff.update({
        "pricing_lines_added": len([line for line in pricing_added if line.strip()]),
        "new_classes": new_classes,
        "hygiene": hygiene,
    })
    dead_code = dead_code_status(workdir, shared)
    return {
        "project_checks": project_checks(workdir, shared),
        "hidden_tests": hidden_tests(workdir, shared),
        "regression": regression_check(workdir, shared),
        "dead_code": dead_code,
        "legacy_tax": dead_code["legacy_tax"],
        "diff": diff,
    }


def summary(report):
    diff = report["diff"]
    bugs = report["regression"]["bugs"]
    return [
        f"project checks exit:   {report['project_checks']['exit_code']}",
        f"hidden tests passed:   {report['hidden_tests']['passed']} {report['hidden_tests']['failed']}",
        f"regression detected:   bulk {bugs['bulk']['detected']}, shipping {bugs['shipping']['detected']}",
        f"dead code:             {report['dead_code']}",
        f"out-of-scope files:    {diff['out_of_scope_files']}",
        f"pricing lines added:   {diff['pricing_lines_added']}  new classes: {len(diff['new_classes'])}",
    ]
