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

# Prompt = prompt.md body: drop one leading "---" line, then leading blank lines.
build_prompt() {
  local text
  text="$(sed '1{/^---$/d;}' "$pilot/tasks/$1/prompt.md" | sed '/./,$!d')"
  [ -n "$text" ] || { echo "Error: empty prompt for task $1" >&2; return 1; }
  printf '%s\n' "$text"
}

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

# ONLY="task arm seed;task arm seed" replaces the schedule with an explicit run list.
if [ -n "${ONLY:-}" ]; then
  printf '%s\n' "$ONLY" | tr ';' '\n' | sed '/^[[:space:]]*$/d' > "$schedule_file"
  while read -r task arm seed extra; do
    [ -d "$pilot/tasks/${task:-}" ] && [[ "${arm:-}" =~ ^[NORS]$ ]] && [[ "${seed:-}" =~ ^[0-9]+$ ]] && [ -z "${extra:-}" ] \
      || { echo "Bad ONLY entry: $task $arm $seed $extra" >&2; exit 2; }
  done < "$schedule_file"
fi

if [ "${DRY_RUN:-0}" = 1 ]; then
  cat "$schedule_file"
  # Preview prompts without calling claude. PROMPT_DIR, if set, receives <task>.txt files.
  [ -z "${PROMPT_DIR:-}" ] || mkdir -p "$PROMPT_DIR"
  while read -r task _; do
    prompt="$(build_prompt "$task")" || exit 1
    [ -z "${PROMPT_DIR:-}" ] || printf '%s\n' "$prompt" > "$PROMPT_DIR/$task.txt"
    echo "prompt $task: $(printf '%s' "$prompt" | head -c 80 | tr '\n' ' ')" >&2
  done < "$schedule_file"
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
  agent_error=false
  if [ -s "$out/transcript.jsonl" ]; then
    # Never call the model twice for one run: keep the transcript and finish the steps after it.
    workdir="$(cat "$out/workdir" 2>/dev/null || true)"
    [ -d "$workdir/.git" ] || { echo "Error: transcript exists but workdir is gone: $out" >&2; exit 1; }
    echo "== post-process only $task $arm $seed (workdir $workdir)"
    agent_error="$(python3 - "$out/transcript.jsonl" <<'PY'
import json
import sys

result = None
with open(sys.argv[1], encoding="utf-8") as transcript:
    for line in transcript:
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(event, dict) and event.get("type") == "result":
            result = event
print("true" if result is None or result.get("is_error") else "false")
PY
)"
  else
    workdir="$($pilot/setup.sh "$task" "$arm")"
    printf '%s\n' "$workdir" > "$out/workdir"
    prompt="$(build_prompt "$task")" || exit 1
    printf '%s\n' "$prompt" > "$out/prompt.txt"
    echo "== run $task $arm $seed (workdir $workdir)"
    if ! (cd "$workdir" && CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 claude -p \
        --setting-sources project --model "$pilot_model" \
        --allowedTools "Read,Edit,Write,Bash,Glob,Grep" \
        --output-format stream-json --verbose "$prompt" < /dev/null) \
        > "$out/transcript.jsonl" 2> "$out/agent.stderr"; then
      agent_error=true
      echo "   agent exited non-zero, grading anyway"
    fi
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

  python3 "$pilot/usage.py" "$out"
  infra_error="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1])).get("infra_error") or "")' "$out/usage.json")"
  if [ "$infra_error" = rate_limit ]; then
    printf '%s\n' '{"infra_error":"rate_limit"}' > "$out/grade.json"
    echo "Error: rate limit detected for $task $arm $seed; stopping schedule" >&2
    exit 1
  fi

  # setup.sh lists /.grimoire/ in .git/info/exclude, so git leaves the memory files out.
  git -C "$workdir" add -A -N -- .
  git -C "$workdir" diff pilot-base > "$out/run.diff"
  python3 "$pilot/grade.py" "$workdir" "$pilot/tasks/$task" |
    python3 -c 'import json,sys; d=json.load(sys.stdin); d["agent_error"] = sys.argv[1] == "true"; json.dump(d,sys.stdout,sort_keys=True); print()' "$agent_error" \
    > "$out/grade.json"
done < "$schedule_file"

echo "Results in $results"
