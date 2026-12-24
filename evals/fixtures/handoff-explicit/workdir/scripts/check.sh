#!/usr/bin/env bash
# Project checks: compile every module, then run the test suite.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m py_compile parser.py report.py cli.py tests/*.py
python3 -m unittest discover -s tests -t . -p 'test_*.py' -v
