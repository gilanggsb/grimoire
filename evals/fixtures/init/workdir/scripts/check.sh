#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m py_compile app.py test_app.py
python3 -m unittest discover -s . -p 'test_*.py' -v
