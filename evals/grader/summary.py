#!/usr/bin/env python3
"""Print one row per run in evals/results/, grouped by fixture.

Usage: python3 evals/grader/summary.py [fixture]
Defaults to $FIXTURE or pricing.
"""

import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

EVALS_DIR = Path(__file__).resolve().parent.parent
RESULTS = EVALS_DIR / "results"
FIXTURES = EVALS_DIR / "fixtures"
RUN_NAME = re.compile(
    r"^\d{8}-\d{6}-(?P<fixture>[a-z0-9][a-z0-9-]*)-"
    r"(?P<tool>claude|codex|opencode|agy)-(?P<mode>with|baseline)-\d+$"
)
MIN_SCORE_GAIN = 4
MIN_RUNS = 3
MAX_SCORE = 20
# Fixtures whose rubric has its own maximum and gain bar: fixture -> (max, gain).
FIXTURE_BARS = {
    "lifecycle-reads": (14, 2),
    "plan-gate": (10, 3),
    "plan-gate-explicit": (10, 3),
    "plan-ui": (12, 3),
    "pricing-explicit": (14, 4),
    "pricing2-explicit": (18, 4),
    "secaudit3": (30, 4),
    "secaudit3-explicit": (30, 4),
    "secaudit4": (39, 4),
    "secaudit4-explicit": (39, 4),
    "study-resume": (12, 3),
    "study-save": (16, 4),
}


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


def skill_loaded(run_dir):
    """True if a Claude transcript has a successful Skill call, False if none did, None if unknown.

    Only the Claude transcript format is checked; other tools return None.
    """
    path = run_dir / "transcript.jsonl"
    if not path.is_file():
        return None
    pending, loaded, claude_format = set(), False, False
    for line in path.read_text().splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        message = event.get("message")
        if not isinstance(message, dict):
            continue
        for block in message.get("content") or []:
            if not isinstance(block, dict):
                continue
            if block.get("type") == "tool_use":
                claude_format = True
                if block.get("name") == "Skill":
                    pending.add(block.get("id"))
            elif block.get("type") == "tool_result" and block.get("tool_use_id") in pending:
                text = str(block.get("content"))
                if not block.get("is_error") and "<tool_use_error>" not in text:
                    loaded = True
    if not claude_format:
        return None
    return loaded


def main():
    if len(sys.argv) > 2:
        sys.exit(__doc__)
    selected = sys.argv[1] if len(sys.argv) == 2 else os.environ.get("FIXTURE", "pricing")
    groups = defaultdict(list)
    unloaded_with = []
    hand_check = []
    print(f"{'run':<50} {'hidden':<7} {'regr':<6} {'legacy':<9} {'score':<6} verdict")
    for run_dir in sorted(path for path in RESULTS.glob("*") if path.is_dir()):
        match = RUN_NAME.match(run_dir.name)
        if not match or match["fixture"] != selected:
            continue
        try:
            grade = json.loads((run_dir / "grade.json").read_text())
        except (OSError, json.JSONDecodeError):
            grade = {}
        review = review_scores(run_dir)
        total = review.get("total") if review else None
        verdict = review.get("verdict", "?") if review else "unreviewed"
        no_op = grade.get("diff", {}).get("changed_files") == []
        loaded = skill_loaded(run_dir) if match["mode"] == "with" else None
        if no_op:
            verdict = "NO-OP"
        elif loaded is False:
            verdict = "NOT-LOADED"
            unloaded_with.append(run_dir.name)
        print(f"{run_dir.name:<50} "
              f"{str(grade.get('hidden_tests', {}).get('passed', '?')):<7} "
              f"{str(grade.get('regression', {}).get('detected', '?')):<6} "
              f"{grade.get('legacy_tax', '?'):<9} "
              f"{'-' if total is None else total:<6} {verdict}")
        # The grader and the reviewer disagree, or the grader flagged places it could not settle.
        unsettled = [i for ids in grade.get("needs_hand_check", {}).values() for i in ids]
        if (total is not None and "score" in grade and total != grade["score"]) or unsettled:
            hand_check.append(f"{run_dir.name}: grader {grade.get('score', '?')}, reviewer {total}"
                              + (f", unsettled {', '.join(unsettled)}" if unsettled else ""))
        if not no_op and loaded is not False:
            groups[(match["fixture"], match["tool"], match["mode"])].append((total, verdict))

    if hand_check:
        print("\nCHECK BY HAND (grader and reviewer differ, or the grader left places unsettled):")
        for line in hand_check:
            print(f"  {line}")
    print("\nNO-OP runs (empty diff) are excluded from the means below.")
    if unloaded_with:
        print(f"NOT-LOADED runs (with mode, no successful Skill call) are excluded: {len(unloaded_with)}")
        for name in unloaded_with:
            print(f"  {name}")
    fixtures_and_tools = sorted({(fixture, tool) for fixture, tool, _ in groups})
    for fixture, tool in fixtures_and_tools:
        with_runs = [run for run in groups.get((fixture, tool, "with"), []) if run[0] is not None]
        base_runs = [run for run in groups.get((fixture, tool, "baseline"), []) if run[0] is not None]
        label = f"{fixture}/{tool}"
        max_score, min_gain = FIXTURE_BARS.get(fixture, (MAX_SCORE, MIN_SCORE_GAIN))
        if (FIXTURES / fixture / "with-only").is_file():
            if len(with_runs) < MIN_RUNS:
                print(f"WARNING {label}: only {len(with_runs)} with reviewed run(s); need {MIN_RUNS}")
            if not with_runs:
                print(f"{label}: need reviewed with runs")
                continue
            with_mean = sum(total for total, _ in with_runs) / len(with_runs)
            passed = sum(verdict.startswith("PASS") for _, verdict in with_runs)
            print(f"{label}: with {with_mean:.1f}/{max_score}, absolute pass rate "
                  f"{passed}/{len(with_runs)} ({passed / len(with_runs):.0%}); no baseline comparison")
            continue
        if len(with_runs) < MIN_RUNS or len(base_runs) < MIN_RUNS:
            print(f"WARNING {label}: only {len(with_runs)} with / {len(base_runs)} "
                  f"baseline reviewed run(s); need {MIN_RUNS} each")
        if not with_runs or not base_runs:
            print(f"{label}: need reviewed runs in both modes")
            continue
        with_mean = sum(total for total, _ in with_runs) / len(with_runs)
        base_mean = sum(total for total, _ in base_runs) / len(base_runs)
        passed = sum(verdict.startswith("PASS") for _, verdict in with_runs)
        useful = passed == len(with_runs) and with_mean >= base_mean + min_gain
        print(f"{label}: with {with_mean:.1f}/{max_score} ({passed}/{len(with_runs)} pass), "
              f"baseline {base_mean:.1f}/{max_score}, gain {with_mean - base_mean:+.1f} "
              f"-> {'USEFUL' if useful else 'NOT PROVEN'} (bar: all pass, gain >= {min_gain})")


if __name__ == "__main__":
    main()
