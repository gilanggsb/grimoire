#!/usr/bin/env bash
# Project checks: this snapshot has no installed dependencies; confirm the source tree is present.
set -euo pipefail
cd "$(dirname "$0")/.."
test -f app/orders/repo.py && test -f openapi.yaml && echo "ok"
