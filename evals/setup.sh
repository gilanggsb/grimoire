#!/usr/bin/env bash
# Creates a fresh benchmark workdir: a copy of a fixture's workdir/ as its own
# git repo, tagged bench-base so grade.py can diff the agent's changes.
# A fixture with generate.py instead of workdir/ has its workdir written by that
# script (for a repo too large to keep in git). A fixture with a workdir-from
# file uses the workdir or generator of the fixture named in that file.
#
# Usage: evals/setup.sh [empty-or-missing-dir] [fixture]
# Defaults: a new temp dir and $FIXTURE or pricing.
# Prints the workdir path.
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
dest="${1:-$(mktemp -d "${TMPDIR:-/tmp}/grimoire-bench.XXXXXX")}"
fixture="${2:-${FIXTURE:-pricing}}"
fixture_dir="$here/fixtures/$fixture"
source_fixture_dir="$fixture_dir"
if [ -f "$fixture_dir/workdir-from" ]; then
  source_fixture_dir="$here/fixtures/$(tr -d '[:space:]' < "$fixture_dir/workdir-from")"
fi
source_dir="$source_fixture_dir/workdir"
generator="$source_fixture_dir/generate.py"

if [ ! -d "$source_dir" ] && [ ! -f "$generator" ]; then
  echo "Error: unknown fixture: $fixture" >&2
  exit 2
fi
if [ -d "$dest" ] && [ -n "$(ls -A "$dest")" ]; then
  echo "Error: $dest is not empty" >&2
  exit 1
fi

mkdir -p "$dest"
if [ -d "$source_dir" ]; then
  cp -R "$source_dir/." "$dest/"
else
  python3 -I "$generator" "$dest"
fi
chmod +x "$dest/scripts/check.sh"
git -C "$dest" init -q
git -C "$dest" add -A
git -C "$dest" -c user.name=bench -c user.email=bench@localhost commit -qm "bench base"
git -C "$dest" tag bench-base
if [ -f "$fixture_dir/setup-extra.sh" ]; then
  (cd "$dest" && FIXTURE_DIR="$fixture_dir" bash "$fixture_dir/setup-extra.sh")
fi
echo "$dest"
