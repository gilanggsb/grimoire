#!/usr/bin/env python3
"""Grade a memory-pilot workdir without exposing hidden tests to it."""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def run_tests(copy: Path, tests: Path, category: str) -> tuple[int, int]:
    hidden = copy / ".pilot-hidden" / category
    if tests.is_dir():
        shutil.copytree(tests, hidden)
    else:
        hidden.mkdir()
    runner = """
import json, sys, unittest
suite = unittest.defaultTestLoader.discover(sys.argv[1])
result = unittest.TextTestRunner(stream=open('/dev/null', 'w')).run(suite)
failed = len(result.failures) + len(result.errors) + len(result.unexpectedSuccesses)
print(json.dumps({'passed': result.testsRun - failed, 'total': result.testsRun}))
"""
    result = subprocess.run(
        [sys.executable, "-c", runner, str(hidden)],
        cwd=copy,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        check=True,
    )
    counts = json.loads(result.stdout)
    return counts["passed"], counts["total"]


def grade(workdir: Path, task_dir: Path) -> dict[str, object]:
    with tempfile.TemporaryDirectory(prefix="grimoire-pilot-grade.") as temp:
        copy = Path(temp) / "workdir"
        shutil.copytree(workdir, copy, symlinks=True)
        f2p_passed, f2p_total = run_tests(
            copy, task_dir / "hidden" / "fail_to_pass", "fail_to_pass"
        )
        p2p_passed, p2p_total = run_tests(
            copy, task_dir / "hidden" / "pass_to_pass", "pass_to_pass"
        )

    check_script = task_dir / "check.py"
    check = subprocess.run(
        [sys.executable, str(check_script), str(workdir)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    ).returncode == 0
    passed = (
        f2p_total > 0
        and p2p_total > 0
        and f2p_passed == f2p_total
        and p2p_passed == p2p_total
        and check
    )
    return {
        "fail_to_pass": {"passed": f2p_passed, "total": f2p_total},
        "pass_to_pass": {"passed": p2p_passed, "total": p2p_total},
        "check": check,
        "pass": passed,
    }


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("usage: grade.py <workdir> <task-dir>")
    print(json.dumps(grade(Path(sys.argv[1]), Path(sys.argv[2])), sort_keys=True))


if __name__ == "__main__":
    main()
