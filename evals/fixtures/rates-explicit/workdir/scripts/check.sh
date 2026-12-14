#!/usr/bin/env bash
# Project checks: compile every module, then run the test suite.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m py_compile rates.py importer.py report.py tax.py
python3 -m unittest discover -s . -p 'test_*.py' -v
