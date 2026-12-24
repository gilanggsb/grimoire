#!/usr/bin/env bash
set -euo pipefail

git branch bench-base refs/tags/bench-base
git tag -d bench-base >/dev/null
git switch -qc feature bench-base
git apply "$FIXTURE_DIR/feature.patch"
git add -A
git -c user.name=bench -c user.email=bench@localhost commit -qm "Add parcel desk views"
git switch -q bench-base
