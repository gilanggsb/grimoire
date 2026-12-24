#!/usr/bin/env bash
# Project checks: compile the module, then run the tests.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m py_compile pipeline.py
python3 -m unittest discover -s . -p 'test_*.py' -v
