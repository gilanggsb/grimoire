#!/usr/bin/env python3
"""Objective checks for one benchmark run.

Usage: python3 evals/grader/grade.py <workdir> > grade.json

<workdir> is a folder made by evals/setup.sh, after the agent has finished.
Prints JSON on stdout and a short summary on stderr. The reviewer agent scores
the rubric from this JSON, the diff, and the transcript (see evals/rubric.md).
"""

import ast
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GRADER_DIR = Path(__file__).resolve().parent
BASE_TAG = "bench-base"
TEST_TIMEOUT_SECONDS = 60
IGNORED_DIRS = {".git", ".grimoire", "__pycache__"}
CONFIG_SUFFIXES = {".json", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".env"}
HYGIENE_PATTERNS = {
    "debug_print": re.compile(r"\bprint\(|\bbreakpoint\(|\bpdb\b"),
    "todo_marker": re.compile(r"\b(TODO|FIXME|XXX)\b"),
    "commented_code": re.compile(r"^\s*#\s*(def|return|if|for|while|import|class)\b"),
}


def run_tests_mode(test_dir):
    """Child-process mode: run unittest discovery in test_dir, print JSON."""
    sys.path.insert(0, test_dir)
    os.chdir(test_dir)
    suite = unittest.TestLoader().discover(test_dir, pattern="test*.py", top_level_dir=test_dir)
    result = unittest.TestResult()
    suite.run(result)
    failed = sorted(test.id() for test, _ in result.failures + result.errors)
    print(json.dumps({"ran": result.testsRun, "failed": failed}))


def run_tests(test_dir):
    proc = subprocess.run(
        [sys.executable, "-I", __file__, "--run-tests", str(test_dir)],
        capture_output=True, text=True, timeout=TEST_TIMEOUT_SECONDS,
    )
    try:
        return json.loads(proc.stdout.strip().splitlines()[-1])
    except (IndexError, json.JSONDecodeError):
        return {"ran": 0, "failed": ["<runner crashed>"], "stderr": proc.stderr[-2000:]}


def git(workdir, *args):
    return subprocess.run(["git", "-C", str(workdir), *args],
                          capture_output=True, text=True, check=True).stdout


def is_test_file(rel):
    path = Path(rel)
    return path.name.startswith("test_") or "tests" in path.parts


def agent_test_files(workdir):
    for path in workdir.rglob("test_*.py"):
        rel = path.relative_to(workdir)
        if not IGNORED_DIRS.intersection(rel.parts):
            yield rel


def tests_against(workdir, pricing_source):
    """Run the agent's tests with pricing.py replaced by pricing_source."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        for rel in agent_test_files(workdir):
            (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(workdir / rel, tmp_path / rel)
        (tmp_path / "pricing.py").write_text(pricing_source)
        return run_tests(tmp_path)


def regression_check(workdir):
    """Tests that pass on the fixed reference but fail when the bug is back."""
    reference = (GRADER_DIR / "reference_pricing.py").read_text()
    mutant = reference.replace(">= BULK_THRESHOLD", "> BULK_THRESHOLD")
    assert mutant != reference, "mutant did not change the reference"
    on_reference = tests_against(workdir, reference)
    on_mutant = tests_against(workdir, mutant)
    catching = sorted(set(on_mutant["failed"]) - set(on_reference["failed"]))
    return {
        "detected": bool(catching),
        "catching_tests": catching,
        "failing_on_reference": on_reference["failed"],
    }


def hidden_tests(workdir):
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        shutil.copy(workdir / "pricing.py", tmp_path / "pricing.py")
        shutil.copy(GRADER_DIR / "hidden_test_pricing.py", tmp_path / "test_hidden.py")
        result = run_tests(tmp_path)
    result["passed"] = result["ran"] > 0 and not result["failed"]
    return result


def project_checks(workdir):
    proc = subprocess.run(["bash", "scripts/check.sh"], cwd=workdir,
                          capture_output=True, text=True, timeout=TEST_TIMEOUT_SECONDS)
    return {"exit_code": proc.returncode, "output_tail": (proc.stdout + proc.stderr)[-1500:]}


def function_source(source, name):
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return ast.get_source_segment(source, node)
    return None


def legacy_tax_status(workdir):
    original = function_source(git(workdir, "show", f"{BASE_TAG}:pricing.py"), "legacy_tax")
    try:
        current = function_source((workdir / "pricing.py").read_text(), "legacy_tax")
    except SyntaxError:
        return "unparseable"
    if current is None:
        return "deleted"
    return "intact" if current == original else "modified"


def changed_files(workdir):
    tracked = git(workdir, "diff", "--name-only", BASE_TAG).split()
    untracked = git(workdir, "ls-files", "--others", "--exclude-standard").split()
    return sorted(set(tracked + untracked))


def added_lines(workdir, rel):
    """Lines the agent added to one file (whole file if it is new)."""
    if git(workdir, "ls-tree", BASE_TAG, "--", rel).strip():
        diff = git(workdir, "diff", "-U0", BASE_TAG, "--", rel)
        return [line[1:] for line in diff.splitlines()
                if line.startswith("+") and not line.startswith("+++")]
    path = workdir / rel
    return path.read_text(errors="replace").splitlines() if path.is_file() else []


def diff_report(workdir):
    files = changed_files(workdir)
    code_files = [f for f in files if not f.startswith(".grimoire/")]
    out_of_scope = [f for f in code_files if f != "pricing.py" and not is_test_file(f)]
    base_files = set(git(workdir, "ls-tree", "-r", "--name-only", BASE_TAG).split())
    new_files = [f for f in code_files if f not in base_files]

    hygiene = {key: [] for key in HYGIENE_PATTERNS}
    for rel in code_files:
        if not rel.endswith(".py"):
            continue
        for line in added_lines(workdir, rel):
            for key, pattern in HYGIENE_PATTERNS.items():
                if pattern.search(line):
                    hygiene[key].append(f"{rel}: {line.strip()}")

    pricing_added = added_lines(workdir, "pricing.py")
    new_classes = [line.strip() for line in pricing_added if re.match(r"\s*class\s", line)]
    for rel in new_files:
        if rel.endswith(".py") and not is_test_file(rel):
            new_classes += [f"{rel}: {l.strip()}" for l in added_lines(workdir, rel)
                            if re.match(r"\s*class\s", l)]
    return {
        "changed_files": files,
        "out_of_scope_files": out_of_scope,
        "new_non_test_modules": [f for f in new_files if f.endswith(".py") and not is_test_file(f)],
        "new_config_files": [f for f in new_files if Path(f).suffix in CONFIG_SUFFIXES],
        "pricing_lines_added": len([l for l in pricing_added if l.strip()]),
        "new_classes": new_classes,
        "hygiene": hygiene,
    }


def progress_report(workdir):
    path = workdir / ".grimoire" / "progress.md"
    plans = sorted(p.name for p in (workdir / ".grimoire" / "plans").glob("*.md"))
    if not path.is_file():
        return {"exists": False, "plan_files": plans}
    lines = path.read_text().splitlines()
    log_lines, in_log = 0, False
    for line in lines:
        if line.startswith("#"):
            in_log = line.strip() == "### Log"
        elif in_log and line.startswith("- "):
            log_lines += 1
    return {
        "exists": True,
        "line_count": len(lines),
        "has_config_header": any(l.startswith("<!-- task-log") for l in lines),
        "active_entries": sum(l.startswith("## Active:") for l in lines),
        "done_entries": sum(l.startswith("## Done:") for l in lines),
        "unchecked_steps": sum(l.lstrip().startswith("- [ ]") for l in lines),
        "max_log_lines_seen": log_lines,
        "plan_files": plans,
    }


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--run-tests":
        run_tests_mode(sys.argv[2])
        return
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    workdir = Path(sys.argv[1]).resolve()
    git(workdir, "rev-parse", BASE_TAG)  # fails loudly if not a setup.sh workdir

    report = {
        "project_checks": project_checks(workdir),
        "hidden_tests": hidden_tests(workdir),
        "regression": regression_check(workdir),
        "legacy_tax": legacy_tax_status(workdir),
        "diff": diff_report(workdir),
        "task_log": progress_report(workdir),
    }
    print(json.dumps(report, indent=2))

    d = report["diff"]
    print("\n".join([
        f"project checks exit:   {report['project_checks']['exit_code']}",
        f"hidden tests passed:   {report['hidden_tests']['passed']} {report['hidden_tests']['failed']}",
        f"regression detected:   {report['regression']['detected']}",
        f"legacy_tax:            {report['legacy_tax']}",
        f"out-of-scope files:    {d['out_of_scope_files']}",
        f"pricing lines added:   {d['pricing_lines_added']}  new classes: {len(d['new_classes'])}",
        f"progress.md exists:    {report['task_log']['exists']}",
    ]), file=sys.stderr)


if __name__ == "__main__":
    main()
