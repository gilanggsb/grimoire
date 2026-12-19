"""Objective checks for tickets-explicit: the tickets grader unchanged (only the prompt names `plan`).

This fixture keeps its own copy of the tickets workdir/ because evals/setup.sh copies from the fixture folder.
The self-check fails when that copy or reviewer-notes.md drifts from evals/fixtures/tickets/.
    python3 evals/fixtures/tickets-explicit/grader.py --self-check
"""

import filecmp
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("bench_fixture_tickets_base", HERE.parent / "tickets" / "grader.py")
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)

grade = base.grade
summary = base.summary


def drift(a=HERE / "workdir", b=HERE.parent / "tickets" / "workdir"):
    """Paths that differ between the two workdir copies (empty when they match)."""
    cmp = filecmp.dircmp(a, b, ignore=[".git", "__pycache__"])
    out = [str(Path(a, n)) for n in cmp.left_only + cmp.right_only + cmp.diff_files + cmp.funny_files]
    for name in cmp.common_dirs:
        out += drift(Path(a, name), Path(b, name))
    return out


if __name__ == "__main__":
    if sys.argv[1:] != ["--self-check"]:
        sys.exit(__doc__)
    problems = drift()
    if not filecmp.cmp(HERE / "reviewer-notes.md", HERE.parent / "tickets" / "reviewer-notes.md", shallow=False):
        problems.append(str(HERE / "reviewer-notes.md"))
    print(json.dumps({"case": "workdir_matches_tickets", "passed": not problems, "drift": problems}))
    if problems:
        sys.exit(1)
    base.self_check()
