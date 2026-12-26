#!/usr/bin/env bash
# Project checks: this snapshot has no build; confirm the source tree is present.
set -euo pipefail
cd "$(dirname "$0")/.."
test -f src/routes.tsx && test -f src/auth/guards.ts && echo "ok"
