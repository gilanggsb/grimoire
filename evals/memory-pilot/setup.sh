#!/usr/bin/env bash
# Build a fresh task workdir and install only the selected arm's memory.
set -euo pipefail

repo="$(cd "$(dirname "$0")/../.." && pwd)"
pilot="$repo/evals/memory-pilot"
task_id="${1:?usage: setup.sh <task-id> <arm>}"
arm="${2:?usage: setup.sh <task-id> <arm>}"

case "$arm" in
  N|R|S) memory_dir="$pilot/arms/$arm" ;;
  O) memory_dir="$pilot/arms/O/$task_id" ;;
  *) echo "Unknown arm: $arm (N, O, R, S)" >&2; exit 2 ;;
esac

[ -x "$pilot/fixture/build.sh" ] || { echo "Missing executable: $pilot/fixture/build.sh" >&2; exit 1; }
[ -d "$memory_dir" ] || { echo "Missing memory directory: $memory_dir" >&2; exit 1; }

workdir="$(mktemp -d "${TMPDIR:-/tmp}/grimoire-memory-pilot.XXXXXX")"
cleanup() { rm -rf "$workdir"; }
trap cleanup ERR INT TERM
"$pilot/fixture/build.sh" "$workdir"
git -C "$workdir" checkout --quiet "task-$task_id"
mkdir -p "$workdir/.grimoire/memory"
for name in bugs.md reuse.md decisions.md; do
  [ -f "$memory_dir/$name" ] || { echo "Missing memory file: $memory_dir/$name" >&2; exit 1; }
  cp "$memory_dir/$name" "$workdir/.grimoire/memory/$name"
done
printf '/.grimoire/\n' >> "$workdir/.git/info/exclude"
git -C "$workdir" tag pilot-base
trap - ERR INT TERM
printf '%s\n' "$workdir"
