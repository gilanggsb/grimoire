"""Objective checks for pricing-explicit: the same workdir, hidden tests, and mutant as pricing."""

import importlib.util
from pathlib import Path

_PATH = Path(__file__).resolve().parent.parent / "pricing" / "grader.py"
_SPEC = importlib.util.spec_from_file_location("bench_fixture_pricing_shared", _PATH)
_PRICING = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_PRICING)

grade = _PRICING.grade
summary = _PRICING.summary
