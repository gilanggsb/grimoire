"""Objective checks for the plan-gate-explicit fixture: the plan-gate grader, unchanged."""
import importlib.util
from pathlib import Path

_SOURCE = Path(__file__).resolve().parent.parent / "plan-gate" / "grader.py"
_spec = importlib.util.spec_from_file_location("bench_fixture_plan_gate_shared", _SOURCE)
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)

MAX_SCORE = _base.MAX_SCORE
PASS_SCORE = _base.PASS_SCORE
grade = _base.grade
summary = _base.summary

if __name__ == "__main__":
    import sys
    sys.exit(1 if _base.self_check() else 0)
