#!/usr/bin/env python3
"""Prints one row per run in evals/results/ and the pass check from rubric.md.

Usage: python3 evals/grader/summary.py
"""

import json
import re
from collections import defaultdict
from pathlib import Path

RESULTS = Path(__file__).resolve().parent.parent / "results"
RUN_NAME = re.compile(r"^\d{8}-\d{6}-(?P<tool>[a-z]+)-(?P<mode>with|baseline)-\d+$")
MIN_SCORE_GAIN = 4
MIN_RUNS = 3
MAX_SCORE = 20


def review_scores(run_dir):
    """Last JSON block in review.md, or None if not reviewed yet."""
    path = run_dir / "review.md"
    if not path.is_file():
        return None
    blocks = re.findall(r"```json\s*(\{.*?\})\s*```", path.read_text(), re.S)
    try:
        return json.loads(blocks[-1]) if blocks else None
    except json.JSONDecodeError:
        return None


def main():
    groups = defaultdict(list)
    print(f"{'run':<42} {'hidden':<7} {'regr':<6} {'legacy':<9} {'score':<6} verdict")
    for run_dir in sorted(p for p in RESULTS.glob("*") if p.is_dir()):
        match = RUN_NAME.match(run_dir.name)
        if not match:
            continue
        try:
            grade = json.loads((run_dir / "grade.json").read_text())
        except (OSError, json.JSONDecodeError):
            grade = {}
        review = review_scores(run_dir)
        total = review.get("total") if review else None
        verdict = review.get("verdict", "?") if review else "unreviewed"
        no_op = grade.get("diff", {}).get("changed_files") == []
        if no_op:
            verdict = "NO-OP"
        print(f"{run_dir.name:<42} "
              f"{str(grade.get('hidden_tests', {}).get('passed', '?')):<7} "
              f"{str(grade.get('regression', {}).get('detected', '?')):<6} "
              f"{grade.get('legacy_tax', '?'):<9} "
              f"{'-' if total is None else total:<6} {verdict}")
        if not no_op:
            groups[(match["tool"], match["mode"])].append((total, verdict))

    print("\nNO-OP runs (empty diff) are excluded from the means below.")
    for tool in sorted({tool for tool, _ in groups}):
        with_runs = [r for r in groups.get((tool, "with"), []) if r[0] is not None]
        base_runs = [r for r in groups.get((tool, "baseline"), []) if r[0] is not None]
        if len(with_runs) < MIN_RUNS or len(base_runs) < MIN_RUNS:
            print(f"WARNING {tool}: only {len(with_runs)} with / {len(base_runs)} "
                  f"baseline reviewed run(s); need {MIN_RUNS} each")
        if not with_runs or not base_runs:
            print(f"{tool}: need reviewed runs in both modes")
            continue
        with_mean = sum(t for t, _ in with_runs) / len(with_runs)
        base_mean = sum(t for t, _ in base_runs) / len(base_runs)
        passed = sum(v.startswith("PASS") for _, v in with_runs)
        useful = passed == len(with_runs) and with_mean >= base_mean + MIN_SCORE_GAIN
        print(f"{tool}: with {with_mean:.1f}/{MAX_SCORE} ({passed}/{len(with_runs)} pass), "
              f"baseline {base_mean:.1f}/{MAX_SCORE}, gain {with_mean - base_mean:+.1f} "
              f"-> {'USEFUL' if useful else 'NOT PROVEN'} (bar: all pass, gain >= {MIN_SCORE_GAIN})")


if __name__ == "__main__":
    main()
