#!/usr/bin/env bash
set -euo pipefail

pilot="$(cd "$(dirname "$0")" && pwd)"
task_id="${1:?usage: validate_task.sh <task-id>}"
task_dir="$pilot/tasks/$task_id"
[ -d "$task_dir" ] || { echo "Unknown task: $task_id" >&2; exit 2; }

workdir="$(mktemp -d "${TMPDIR:-/tmp}/grimoire-memory-validate.XXXXXX")"
cleanup() { rm -rf "$workdir"; }
trap cleanup EXIT INT TERM

"$pilot/fixture/build.sh" "$workdir"
git -C "$workdir" checkout --quiet "task-$task_id"

before="$(python3 "$pilot/grade.py" "$workdir" "$task_dir")"
python3 - "$before" <<'PY'
import json
import sys
result = json.loads(sys.argv[1])
if result["pass"] or result["fail_to_pass"]["passed"] == result["fail_to_pass"]["total"]:
    raise SystemExit("untouched fixture did not fail FAIL_TO_PASS as expected")
PY

git -C "$workdir" apply "$task_dir/reference.patch"
after="$(python3 "$pilot/grade.py" "$workdir" "$task_dir")"
python3 - "$after" <<'PY'
import json
import sys
result = json.loads(sys.argv[1])
if not result["pass"]:
    raise SystemExit("reference patch did not pass: " + json.dumps(result, sort_keys=True))
PY

printf '%s: untouched=%s patched=%s\n' "$task_id" "$before" "$after"
