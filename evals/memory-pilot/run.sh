#!/usr/bin/env bash
# Run a randomized stage of the paired Claude Code memory pilot.
set -euo pipefail

repo="$(cd "$(dirname "$0")/../.." && pwd)"
pilot="$repo/evals/memory-pilot"
stage="${STAGE:?set STAGE=A or STAGE=B}"
seeds="${SEEDS:-3}"
pilot_model="${PILOT_MODEL:-claude-sonnet-5-5}"
stamp="${STAMP:-$(date +%Y%m%d-%H%M%S)}"
schedule_file="$(mktemp "${TMPDIR:-/tmp}/grimoire-memory-schedule.XXXXXX")"
trap 'rm -f "$schedule_file"' EXIT

case "$stage" in A|B) ;; *) echo "Unknown stage: $stage (A or B)" >&2; exit 2 ;; esac
python3 "$pilot/schedule.py" --stage "$stage" --seeds "$seeds" \
  --tasks-dir "$pilot/tasks" --arms-dir "$pilot/arms" > "$schedule_file"

if [ "${CALIBRATE:-0}" = 1 ]; then
  python3 - "$stage" "$schedule_file" <<'PY' > "$schedule_file.calibrate"
import sys
stage, path = sys.argv[1:]
wanted = ("N", "O") if stage == "A" else ("R", "S")
runs = [line.split() for line in open(path, encoding="utf-8")]
for arm in wanted:
    eligible = [run for run in runs if run[1] == arm]
    if eligible:
        print(*min(eligible, key=lambda run: (run[0], int(run[2]))))
PY
  mv "$schedule_file.calibrate" "$schedule_file"
fi

if [ "${DRY_RUN:-0}" = 1 ]; then
  cat "$schedule_file"
  exit 0
fi

command -v claude >/dev/null || { echo "Not found: claude" >&2; exit 1; }
skill_links=("$HOME/.claude/skills/grimoire" "$HOME/.agents/skills/grimoire" "$HOME/.gemini/config/skills/grimoire")
points_here() { [ "$(realpath "$1" 2>/dev/null)" = "$repo/skills/grimoire" ]; }
was_installed=false
for link in "${skill_links[@]}"; do points_here "$link" && was_installed=true; done
restore() {
  rm -f "$schedule_file"
  if $was_installed; then "$repo/install.sh" >/dev/null; fi
}
trap restore EXIT
"$repo/install.sh" --uninstall >/dev/null
for link in "${skill_links[@]}"; do
  if [ -e "$link" ] || [ -L "$link" ]; then
    echo "Error: $link still exists, so the pilot could use an installed Grimoire skill." >&2
    echo "Move it out of the way and retry." >&2
    exit 1
  fi
done

results="$pilot/results/$stamp"
mkdir -p "$results"
while read -r task arm seed; do
  out="$results/$task-$arm-$seed"
  if [ -f "$out/grade.json" ]; then
    echo "== skip $task $arm $seed (already graded)"
    continue
  fi
  mkdir -p "$out"
  workdir="$($pilot/setup.sh "$task" "$arm")"
  printf '%s\n' "$workdir" > "$out/workdir"
  prompt="$(sed '1,/^---$/d' "$pilot/tasks/$task/prompt.md" | sed '/./,$!d')"
  echo "== run $task $arm $seed (workdir $workdir)"
  agent_error=false
  if ! (cd "$workdir" && CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 claude -p \
      --setting-sources project --model "$pilot_model" \
      --allowedTools "Read,Edit,Write,Bash,Glob,Grep" \
      --output-format stream-json --verbose "$prompt") \
      > "$out/transcript.jsonl" 2> "$out/agent.stderr"; then
    agent_error=true
    echo "   agent exited non-zero, grading anyway"
  fi
  python3 - "$out/transcript.jsonl" <<'PY' > "$out/model.txt"
import json
import sys

model = "unknown"
with open(sys.argv[1], encoding="utf-8") as transcript:
    for line in transcript:
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "system" and event.get("subtype") == "init":
            model = event.get("model") or "unknown"
            break
print(model)
PY

  git -C "$workdir" add -A -N -- . ':(exclude).grimoire'
  git -C "$workdir" diff pilot-base -- . ':(exclude).grimoire' > "$out/run.diff"
  python3 "$pilot/grade.py" "$workdir" "$pilot/tasks/$task" |
    python3 -c 'import json,sys; d=json.load(sys.stdin); d["agent_error"] = sys.argv[1] == "true"; json.dump(d,sys.stdout,sort_keys=True); print()' "$agent_error" \
    > "$out/grade.json"
  if [ -f "$pilot/usage.py" ]; then
    python3 "$pilot/usage.py" "$out"
  fi
done < "$schedule_file"

echo "Results in $results"
