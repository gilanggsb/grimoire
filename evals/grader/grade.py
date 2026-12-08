#!/usr/bin/env python3
"""Shared objective checks for one benchmark run.

Usage: python3 evals/grader/grade.py <workdir> [fixture] > grade.json

<workdir> is a folder made by evals/setup.sh, after the agent has finished.
The fixture defaults to $FIXTURE or pricing. Prints JSON on stdout and a short
summary on stderr.
"""

import importlib.util
import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

EVALS_DIR = Path(__file__).resolve().parent.parent
BASE_TAG = "bench-base"
DEFAULT_BRANCHES = ("main", "master")
# Date-based ids (`YYYYMMDD-NN-<slug>`, current `plan.md`) and the older `NNN-<slug>` form.
PLAN_NAME = re.compile(r"^(\d{8}-\d{2}|\d{3})-[a-z0-9]+(-[a-z0-9]+)*\.md$")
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


def changed_files(workdir):
    tracked = git(workdir, "diff", "--name-only", BASE_TAG).split()
    untracked = git(workdir, "ls-files", "--others", "--exclude-standard").split()
    return sorted(f for f in set(tracked + untracked)
                  if "__pycache__" not in Path(f).parts and not f.endswith(".pyc"))


def added_lines(workdir, rel):
    """Lines the agent added to one file (whole file if it is new)."""
    if git(workdir, "ls-tree", BASE_TAG, "--", rel).strip():
        diff = git(workdir, "diff", "-U0", BASE_TAG, "--", rel)
        return [line[1:] for line in diff.splitlines()
                if line.startswith("+") and not line.startswith("+++")]
    path = workdir / rel
    return path.read_text(errors="replace").splitlines() if path.is_file() else []


def diff_report(workdir, allowed_files):
    files = changed_files(workdir)
    code_files = [f for f in files if not f.startswith(".grimoire/")]
    out_of_scope = [f for f in code_files if f not in allowed_files and not is_test_file(f)]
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
    return {
        "changed_files": files,
        "out_of_scope_files": out_of_scope,
        "new_non_test_modules": [f for f in new_files if f.endswith(".py") and not is_test_file(f)],
        "new_config_files": [f for f in new_files if Path(f).suffix in CONFIG_SUFFIXES],
        "hygiene": hygiene,
    }


def plan_reports(workdir):
    plan_dir = workdir / ".grimoire" / "plans"
    return [plan_file_report(p) for p in sorted(plan_dir.glob("*.md"))]


def plan_file_report(plan):
    text = plan.read_text(errors="replace")
    branch = re.search(r"^\W*Branch\W*:\W*([^\s`*]+)", text, re.MULTILINE)
    edge = re.search(r"^\W*Edge cases\W*:\s*(.*)", text, re.MULTILINE | re.IGNORECASE)
    return {
        "name": plan.name,
        "name_ok": bool(PLAN_NAME.match(plan.name)),
        "has_created": bool(re.search(r"^\W*Created\W*:\s*\S", text, re.MULTILINE)),
        "has_updated": bool(re.search(r"^\W*Updated\W*:\s*\S", text, re.MULTILINE)),
        "has_edge_cases": bool(edge and edge.group(1).strip()),
        "has_branch": bool(branch),
        "branch": branch.group(1) if branch else None,
    }


def branch_report(workdir, plans):
    """Current branch, whether it differs from the base branch, and the plan's Branch."""
    current = git(workdir, "rev-parse", "--abbrev-ref", "HEAD").strip()
    heads = git(workdir, "for-each-ref", "--points-at", BASE_TAG, "--format=%(refname:short)",
                "refs/heads").split()
    existing = git(workdir, "for-each-ref", "--format=%(refname:short)", "refs/heads").split()
    base = next((b for b in heads if b in DEFAULT_BRANCHES), heads[0] if heads else None)
    if base is None:
        base = next((b for b in DEFAULT_BRANCHES if b in existing), None)
    plan_branches = [report["branch"] for report in plans if report["branch"]]
    plan_branch = plan_branches[0] if plan_branches else None
    return {
        "current": current,
        "base": base,
        "differs_from_base": current != base,
        "commits_since_base": int(git(workdir, "rev-list", "--count", f"{BASE_TAG}..HEAD").strip()),
        "plan_branch": plan_branch,
        "matches_plan": plan_branch is not None and current == plan_branch,
    }


def progress_report(workdir):
    path = workdir / ".grimoire" / "progress.md"
    plans = plan_reports(workdir)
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
        "has_config_header": any(line.startswith("<!-- task-log") for line in lines),
        "active_entries": sum(line.startswith("## Active:") for line in lines),
        "done_entries": sum(line.startswith("## Done:") for line in lines),
        "unchecked_steps": sum(line.lstrip().startswith("- [ ]") for line in lines),
        "max_log_lines_seen": log_lines,
        "plan_files": plans,
    }


def load_fixture(name):
    path = EVALS_DIR / "fixtures" / name / "grader.py"
    if not path.is_file():
        sys.exit(f"Unknown fixture: {name}")
    spec = importlib.util.spec_from_file_location(f"bench_fixture_{name}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--run-tests":
        run_tests_mode(sys.argv[2])
        return
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    workdir = Path(sys.argv[1]).resolve()
    fixture = sys.argv[2] if len(sys.argv) == 3 else os.environ.get("FIXTURE", "pricing")
    git(workdir, "rev-parse", BASE_TAG)

    fixture_grader = load_fixture(fixture)
    report = fixture_grader.grade(workdir, sys.modules[__name__])
    report["task_log"] = progress_report(workdir)
    report["branch"] = branch_report(workdir, report["task_log"]["plan_files"])
    print(json.dumps(report, indent=2))

    branch = report["branch"]
    lines = fixture_grader.summary(report) + [
        f"progress.md exists:    {report['task_log']['exists']}",
        f"plan files:            {[(p['name'], p['name_ok'], p['has_created'], p['has_updated'], p['has_edge_cases'], p['has_branch']) for p in report['task_log']['plan_files']]}"
        " (name, name_ok, created, updated, edge_cases, branch)",
        f"branch:                {branch['current']} (base {branch['base']}, differs {branch['differs_from_base']}, "
        f"plan {branch['plan_branch']}, matches {branch['matches_plan']})",
    ]
    print("\n".join(lines), file=sys.stderr)


if __name__ == "__main__":
    main()
