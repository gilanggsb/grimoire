"""Pricing-specific objective checks for the pricing benchmark fixture."""

import ast
import shutil
import subprocess
import tempfile
from pathlib import Path

FIXTURE_DIR = Path(__file__).resolve().parent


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
    """Tests that pass on the fixed reference but fail when the bug is back."""
    reference = (FIXTURE_DIR / "reference_pricing.py").read_text()
    mutant = reference.replace(">= BULK_THRESHOLD", "> BULK_THRESHOLD")
    assert mutant != reference, "mutant did not change the reference"
    on_reference = tests_against(workdir, reference, shared)
    on_mutant = tests_against(workdir, mutant, shared)
    catching = sorted(set(on_mutant["failed"]) - set(on_reference["failed"]))
    return {
        "detected": bool(catching),
        "catching_tests": catching,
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


def legacy_tax_status(workdir, shared):
    original = function_source(shared.git(workdir, "show", f"{shared.BASE_TAG}:pricing.py"), "legacy_tax")
    try:
        current = function_source((workdir / "pricing.py").read_text(), "legacy_tax")
    except SyntaxError:
        return "unparseable"
    if current is None:
        return "deleted"
    return "intact" if current == original else "modified"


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
    return {
        "project_checks": project_checks(workdir, shared),
        "hidden_tests": hidden_tests(workdir, shared),
        "regression": regression_check(workdir, shared),
        "legacy_tax": legacy_tax_status(workdir, shared),
        "diff": diff,
    }


def summary(report):
    diff = report["diff"]
    return [
        f"project checks exit:   {report['project_checks']['exit_code']}",
        f"hidden tests passed:   {report['hidden_tests']['passed']} {report['hidden_tests']['failed']}",
        f"regression detected:   {report['regression']['detected']}",
        f"legacy_tax:            {report['legacy_tax']}",
        f"out-of-scope files:    {diff['out_of_scope_files']}",
        f"pricing lines added:   {diff['pricing_lines_added']}  new classes: {len(diff['new_classes'])}",
    ]
