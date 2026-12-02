#!/usr/bin/env bash
# Creates a fresh benchmark workdir: a copy of a fixture's workdir/ as its own
# git repo, tagged bench-base so grade.py can diff the agent's changes.
#
# Usage: evals/setup.sh [empty-or-missing-dir] [fixture]
# Defaults: a new temp dir and $FIXTURE or pricing.
# Prints the workdir path.
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
dest="${1:-$(mktemp -d "${TMPDIR:-/tmp}/grimoire-bench.XXXXXX")}"
fixture="${2:-${FIXTURE:-pricing}}"
fixture_dir="$here/fixtures/$fixture"
source_dir="$fixture_dir/workdir"

if [ ! -d "$source_dir" ]; then
  echo "Error: unknown fixture: $fixture" >&2
  exit 2
fi
if [ -d "$dest" ] && [ -n "$(ls -A "$dest")" ]; then
  echo "Error: $dest is not empty" >&2
  exit 1
fi

mkdir -p "$dest"
cp -R "$source_dir/." "$dest/"
chmod +x "$dest/scripts/check.sh"
git -C "$dest" init -q
git -C "$dest" add -A
git -C "$dest" -c user.name=bench -c user.email=bench@localhost commit -qm "bench base"
git -C "$dest" tag bench-base
if [ -f "$fixture_dir/setup-extra.sh" ]; then
  (cd "$dest" && FIXTURE_DIR="$fixture_dir" bash "$fixture_dir/setup-extra.sh")
fi
echo "$dest"
