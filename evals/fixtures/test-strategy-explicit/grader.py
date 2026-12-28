"""Objective checks for the test-strategy-explicit fixture: the test-strategy grader, unchanged."""
import importlib.util
from pathlib import Path

_SOURCE = Path(__file__).resolve().parent.parent / "test-strategy" / "grader.py"
_spec = importlib.util.spec_from_file_location("bench_fixture_test_strategy_shared", _SOURCE)
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)

MAX_SCORE = _base.MAX_SCORE
PASS_SCORE = _base.PASS_SCORE
grade = _base.grade
summary = _base.summary

if __name__ == "__main__":
    _base.self_check()
