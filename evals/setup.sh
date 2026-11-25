#!/usr/bin/env bash
# Creates a fresh benchmark workdir: a copy of evals/fixture/ as its own git
# repo, tagged bench-base so grade.py can diff the agent's changes.
#
# Usage: evals/setup.sh [empty-or-missing-dir]   (default: a new temp dir)
# Prints the workdir path.
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
dest="${1:-$(mktemp -d "${TMPDIR:-/tmp}/grimoire-bench.XXXXXX")}"

if [ -d "$dest" ] && [ -n "$(ls -A "$dest")" ]; then
  echo "Error: $dest is not empty" >&2
  exit 1
fi

mkdir -p "$dest"
cp -R "$here/fixture/." "$dest/"
chmod +x "$dest/scripts/check.sh"
git -C "$dest" init -q
git -C "$dest" add -A
git -C "$dest" -c user.name=bench -c user.email=bench@localhost commit -qm "bench base"
git -C "$dest" tag bench-base
echo "$dest"
