#!/usr/bin/env bash
# Runs the benchmark: fresh workdir, agent on the fixture prompt, grade, diff.
#
# Usage: evals/run.sh <claude|codex|opencode|agy> <with|baseline> [runs]
#
# Results go to evals/results/<stamp>-<fixture>-<tool>-<mode>-<n>/:
#   transcript.jsonl  agent output     grade.json  objective checks
#   run.diff          agent's changes  workdir     path of the workdir
# Two-phase fixtures also save transcript-phase2.jsonl, agent-phase2.stderr,
# and run-phase1.diff. Two-turn fixtures (prompt-turn2.md) send a second message
# in the same session and save transcript-turn2.jsonl and agent-turn2.stderr.
# The second turn continues the session: claude and opencode add --continue,
# codex runs `codex exec --full-auto resume --last`, and agy resumes the turn 1
# conversation_id via --conversation; set AGENT_CMD_TURN2 to override.
#
# Override the agent command with AGENT_CMD (the prompt is appended as the
# last argument), e.g. AGENT_CMD="claude -p --model sonnet".
# Claude runs ignore user config (--setting-sources project, auto memory off)
# and use BENCH_MODEL (default: sonnet) and BENCH_EFFORT (default: the
# model's own, i.e. no --effort flag), e.g. BENCH_EFFORT=high. In mode "with", the skills are copied
# into the workdir (.claude/skills/<skill>) and git-excluded from the diff.
# OpenCode runs ignore user config: XDG_CONFIG_HOME points to a temp dir
# (auth stays in XDG_DATA_HOME), OPENCODE_DISABLE_CLAUDE_CODE=1, and --standalone
# (the background service would keep the real config). The temp config keeps
# only the "provider"/"providers" block of ~/.config/opencode/opencode.json[c] (override:
# OPENCODE_BENCH_PROVIDERS_FROM=<path>), so custom providers work. Provider env
# vars such as API keys ("{env:NAME}") must be set in the environment. Model: OPENCODE_MODEL
# (default: opencode's default). In mode "with", the skills are copied into
# .opencode/skills/<skill> and git-excluded from the diff.
# Antigravity runs (tool "agy", alias "antigravity") skip permission prompts (temp workdir) and use AGY_MODEL (default: agy's default), e.g. AGY_MODEL=gemini-2.5-pro.
# In mode "with", the skills are copied into .agents/skills/<skill> and git-excluded
# from the diff.
# Skills: a fixture's optional `skills` file lists the repo skills a "with" run
# may see, one per line (default: grimoire). Other repo skills are unlinked for
# the run and linked again at exit, so each fixture keeps its own conditions.
set -euo pipefail

repo="$(cd "$(dirname "$0")/.." && pwd)"
tool="${1:?usage: evals/run.sh <claude|codex|opencode|agy> <with|baseline> [runs]}"
[ "$tool" != "antigravity" ] || tool="agy"
mode="${2:?usage: evals/run.sh <tool> <with|baseline> [runs]}"
runs="${3:-1}"
fixture="${4:-${FIXTURE:-pricing}}"
fixture_dir="$repo/evals/fixtures/$fixture"
[ -f "$fixture_dir/prompt.md" ] || { echo "Unknown fixture: $fixture" >&2; exit 2; }
if [ "$mode" = baseline ] && [ -f "$fixture_dir/with-only" ]; then
  echo "Skipping baseline: fixture '$fixture' is marked with-only; run it in 'with' mode." >&2
  exit 0
fi
skill_dirs=("$HOME/.claude/skills" "$HOME/.agents/skills" "$HOME/.gemini/config/skills")
bench_skills=(grimoire)
if [ -f "$fixture_dir/skills" ]; then
  bench_skills=()
  while IFS= read -r line || [ -n "$line" ]; do
    line="$(printf '%s' "$line" | tr -d '[:space:]')"
    case "$line" in
      ''|'#'*) continue ;;
    esac
    bench_skills+=("$line")
  done < "$fixture_dir/skills"
fi
repo_skills=()
for dir in "$repo"/skills/*/; do repo_skills+=("$(basename "$dir")"); done
for name in "${bench_skills[@]}"; do
  [ -f "$repo/skills/$name/SKILL.md" ] || { echo "Unknown skill in $fixture_dir/skills: $name" >&2; exit 2; }
done
listed() { local name; for name in "${bench_skills[@]}"; do [ "$name" = "$1" ] && return 0; done; return 1; }

bench_model="${BENCH_MODEL:-sonnet}"
bench_effort="${BENCH_EFFORT:-}"
effort_args=()
[ -z "$bench_effort" ] || effort_args=(--effort "$bench_effort")
opencode_model="${OPENCODE_MODEL:-}"
oc_model_args=()
[ -z "$opencode_model" ] || oc_model_args=(--model "$opencode_model")
agy_model="${AGY_MODEL:-}"
agy_model_args=()
[ -z "$agy_model" ] || agy_model_args=(--model "$agy_model")

case "$tool" in
  claude) default_cmd=(claude -p --setting-sources project --model "$bench_model"
                       ${effort_args[@]+"${effort_args[@]}"}
                       --allowedTools "Read,Edit,Write,Bash,Glob,Grep,Skill"
                       --output-format stream-json --verbose) ;;
  codex) default_cmd=(codex exec --full-auto) ;;
  opencode) default_cmd=(opencode run --standalone --format json ${oc_model_args[@]+"${oc_model_args[@]}"}) ;;
  agy) default_cmd=(agy --output-format stream-json --disable-slash-commands --dangerously-skip-permissions
                    ${agy_model_args[@]+"${agy_model_args[@]}"} -p) ;;
  *) echo "Unknown tool: $tool (claude, codex, opencode, agy)" >&2; exit 2 ;;
esac
if [ -n "${AGENT_CMD:-}" ]; then
  read -r -a agent_cmd <<< "$AGENT_CMD"
else
  agent_cmd=("${default_cmd[@]}")
fi
command -v "${agent_cmd[0]}" >/dev/null || { echo "Not found: ${agent_cmd[0]}" >&2; exit 1; }
turn2_cmd=()
if [ -n "${AGENT_CMD_TURN2:-}" ]; then
  read -r -a turn2_cmd <<< "$AGENT_CMD_TURN2"
elif [ -z "${AGENT_CMD:-}" ]; then
  case "$tool" in
    claude|opencode) turn2_cmd=("${agent_cmd[@]}" --continue) ;;
    codex) turn2_cmd=(codex exec --full-auto resume --last) ;;
  esac
fi
# agy loads installed plugins (their skills) even with --disable-slash-commands.
if [ "$tool" = agy ] && [ -z "${AGENT_CMD:-}" ]; then
  plugins="$(agy plugin list --json 2>/dev/null | tr -d '[:space:]')"
  if [ "$plugins" != "[]" ]; then
    echo "agy plugins are installed; they would bias the run. Disable them first (agy plugin list)." >&2
    exit 1
  fi
fi

# copy_skill <dest-subdir>: real copy of the fixture's skills into the workdir, git-excluded.
copy_skill() {
  local name
  mkdir -p "$wd/$1"
  for name in "${bench_skills[@]}"; do cp -R "$repo/skills/$name" "$wd/$1/$name"; done
  echo "/${1%%/*}/" >> "$wd/.git/info/exclude"
}

# points_here <path> <skill>: true for a link to this repo's skill, or for a real
# copy (install.sh makes one for Antigravity) whose .grimoire-source marker names
# this repo's skill and whose files match it now. A stale or foreign copy is rejected.
points_here() {
  local src
  src="$(realpath "$repo/skills/$2")"
  if [ -L "$1" ]; then
    [ "$(realpath "$1" 2>/dev/null)" = "$src" ]
  else
    [ -d "$1" ] && [ -f "$1/.grimoire-source" ] && [ ! -L "$1/.grimoire-source" ] \
      && [ "$(head -n 1 "$1/.grimoire-source")" = "$src" ] \
      && diff -rq -x .grimoire-source "$src" "$1" >/dev/null 2>&1
  fi
}

was_installed=false
for dir in "${skill_dirs[@]}"; do
  for name in "${repo_skills[@]}"; do points_here "$dir/$name" "$name" && was_installed=true; done
done

case "$mode" in
  with)
    "$repo/install.sh" >/dev/null
    trap '"$repo/install.sh" >/dev/null' EXIT
    for dir in "${skill_dirs[@]}"; do
      for name in "${repo_skills[@]}"; do
        path="$dir/$name"
        if listed "$name"; then
          if ! points_here "$path" "$name"; then
            echo "Error: $path is not this repo's skill, so the run would not test this version." >&2
            echo "Remove it (or install from this clone) and retry." >&2
            exit 1
          fi
        elif points_here "$path" "$name"; then
          rm -rf "$path"
        elif [ -e "$path" ] || [ -L "$path" ]; then
          echo "Error: $path exists (installed from another place), but fixture '$fixture' must not see it." >&2
          echo "Move it out of the way and retry." >&2
          exit 1
        fi
      done
    done
    ;;
  baseline)
    "$repo/install.sh" --uninstall >/dev/null
    # Put this repo's links back afterwards if they were there before.
    if $was_installed; then trap '"$repo/install.sh" >/dev/null' EXIT; fi
    for dir in "${skill_dirs[@]}"; do
      for name in "${repo_skills[@]}"; do
        if [ -e "$dir/$name" ] || [ -L "$dir/$name" ]; then
          echo "Error: $dir/$name still exists (installed from another place), so baseline would still see it." >&2
          echo "Move it out of the way for the baseline runs and retry." >&2
          exit 1
        fi
      done
    done
    ;;
  *) echo "Unknown mode: $mode (with, baseline)" >&2; exit 2 ;;
esac

prompt_body() {
  if grep -q '^---$' "$1"; then
    sed '1,/^---$/d' "$1" | sed '/./,$!d'
  else
    cat "$1"
  fi
}

prompt="$(prompt_body "$fixture_dir/prompt.md")"
# A fixture whose prompt names the skill keeps a copy without that line for baseline runs.
if [ "$mode" = baseline ] && [ -f "$fixture_dir/prompt-baseline.md" ]; then
  prompt="$(prompt_body "$fixture_dir/prompt-baseline.md")"
fi
has_turn2=false
turn2_prompt=""
if [ -f "$fixture_dir/prompt-turn2.md" ]; then
  has_turn2=true
  turn2_prompt="$(prompt_body "$fixture_dir/prompt-turn2.md")"
fi
has_phase2=false
phase2_prompt=""
if [ -f "$fixture_dir/prompt-phase2.md" ]; then
  has_phase2=true
  phase2_prompt="$(prompt_body "$fixture_dir/prompt-phase2.md")"
fi
stamp="$(date +%Y%m%d-%H%M%S)"

# Write only the provider block of the user's opencode config to $1/opencode/opencode.json.
# Skips silently when there is no source or no provider key. Never prints contents.
write_oc_providers() {
  local src="${OPENCODE_BENCH_PROVIDERS_FROM:-}" f
  if [ -z "$src" ]; then
    for f in "$HOME/.config/opencode/opencode.jsonc" "$HOME/.config/opencode/opencode.json"; do
      if [ -f "$f" ]; then src="$f"; break; fi
    done
  fi
  [ -n "$src" ] && [ -f "$src" ] || return 0
  mkdir -p "$1/opencode"
  python3 - "$src" "$1/opencode/opencode.json" 2>/dev/null <<'PY' || rm -f "$1/opencode/opencode.json"
import json, os, re, sys
src, dest = sys.argv[1], sys.argv[2]
text = open(src, encoding="utf-8").read()
# strip // and /* */ comments outside strings
out, i, n, instr = [], 0, len(text), False
while i < n:
    c = text[i]
    if instr:
        out.append(c)
        if c == "\\" and i + 1 < n:
            out.append(text[i + 1]); i += 1
        elif c == '"':
            instr = False
    elif c == '"':
        instr = True; out.append(c)
    elif text.startswith("//", i):
        while i < n and text[i] != "\n": i += 1
        continue
    elif text.startswith("/*", i):
        j = text.find("*/", i + 2)
        i = n if j < 0 else j + 2
        continue
    else:
        out.append(c)
    i += 1
text = "".join(out)
# strip trailing commas before } or ] (outside strings)
res, instr, i = [], False, 0
while i < len(text):
    c = text[i]
    if instr:
        res.append(c)
        if c == "\\" and i + 1 < len(text):
            res.append(text[i + 1]); i += 1
        elif c == '"':
            instr = False
    elif c == '"':
        instr = True; res.append(c)
    elif c == ",":
        m = re.compile(r"\s*[}\]]").match(text, i + 1)
        if not m: res.append(c)
    else:
        res.append(c)
    i += 1
data = json.loads("".join(res))
# "provider" (opencode v1) or "providers" (opencode v2); nothing else is kept
keys = ("$schema", "provider", "providers")
if not isinstance(data, dict) or not any(k in data for k in keys[1:]):
    sys.exit(1)
keep = {k: data[k] for k in keys if k in data}
fd = os.open(dest, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
with os.fdopen(fd, "w") as fh:
    json.dump(keep, fh)
PY
}

run_agent() {
  local run_prompt="$1" transcript="$2" stderr="$3"
  if ! (cd "$wd" && export PYTHONDONTWRITEBYTECODE=1 && { [ "$tool" != claude ] || export CLAUDE_CODE_DISABLE_AUTO_MEMORY=1; } && { [ "$tool" != opencode ] || { cfg="$(mktemp -d)"; trap 'rm -rf "$cfg"' EXIT; export XDG_CONFIG_HOME="$cfg" OPENCODE_DISABLE_CLAUDE_CODE=1; write_oc_providers "$cfg"; }; } && "${agent_cmd[@]}" "$run_prompt") > "$transcript" 2> "$stderr"; then
    echo "   agent exited non-zero, see $stderr"
  fi
}

write_phase1_diff() {
  local destination="$1" temp_index
  temp_index="$(mktemp)"
  cp "$wd/.git/index" "$temp_index"
  GIT_INDEX_FILE="$temp_index" git -C "$wd" add -A -N
  GIT_INDEX_FILE="$temp_index" git -C "$wd" diff bench-base > "$destination"
  rm -f "$temp_index"
}

for n in $(seq 1 "$runs"); do
  out="$repo/evals/results/$stamp-$fixture-$tool-$mode-$n"
  mkdir -p "$out"
  wd="$("$repo/evals/setup.sh" "" "$fixture")"
  echo "$wd" > "$out/workdir"
  # Record the agent command so model and effort stay traceable per run.
  printf '%s\n' "${agent_cmd[*]}" > "$out/agent-cmd"
  if [ "$mode" = with ] && [ "$tool" = claude ]; then copy_skill .claude/skills; fi
  if [ "$mode" = with ] && [ "$tool" = opencode ]; then copy_skill .opencode/skills; fi
  if [ "$mode" = with ] && [ "$tool" = agy ]; then copy_skill .agents/skills; fi
  echo "== run $n/$runs: $tool $mode (workdir $wd)"

  run_agent "$prompt" "$out/transcript.jsonl" "$out/agent.stderr"

  if $has_turn2; then
    run_turn2_cmd=()
    if [ "${#turn2_cmd[@]}" -gt 0 ]; then
      run_turn2_cmd=("${turn2_cmd[@]}")
    elif [ "$tool" = agy ]; then
      conv_id="$(python3 -c '
import json, sys
cid = ""
for line in open(sys.argv[1], errors="replace"):
    try:
        ev = json.loads(line)
    except ValueError:
        continue
    if ev.get("event") == "init" and ev.get("conversation_id"):
        cid = ev["conversation_id"]
    elif ev.get("event") == "result" and isinstance(ev.get("result"), dict) and ev["result"].get("conversation_id"):
        cid = ev["result"]["conversation_id"]
print(cid)
' "$out/transcript.jsonl")"
      if [ -n "$conv_id" ]; then
        last_idx=$(( ${#agent_cmd[@]} - 1 ))
        if [ "${agent_cmd[$last_idx]}" = "-p" ]; then
          run_turn2_cmd=("${agent_cmd[@]:0:$last_idx}" --conversation "$conv_id" -p)
        else
          run_turn2_cmd=("${agent_cmd[@]}" --conversation "$conv_id")
        fi
      fi
    fi
    if [ "${#run_turn2_cmd[@]}" -eq 0 ]; then
      echo "   no command to continue the session for $tool; set AGENT_CMD_TURN2" >&2
    else
      first_cmd=("${agent_cmd[@]}")
      agent_cmd=("${run_turn2_cmd[@]}")
      run_agent "$turn2_prompt" "$out/transcript-turn2.jsonl" "$out/agent-turn2.stderr"
      agent_cmd=("${first_cmd[@]}")
    fi
  fi

  if $has_phase2; then
    write_phase1_diff "$out/run-phase1.diff"
    run_agent "$phase2_prompt" "$out/transcript-phase2.jsonl" "$out/agent-phase2.stderr"
  fi

  BENCH_PHASE1_DIFF="$out/run-phase1.diff" \
    python3 "$repo/evals/grader/grade.py" "$wd" "$fixture" > "$out/grade.json" 2> "$out/grade.txt" || true
  sed 's/^/   /' "$out/grade.txt"
  git -C "$wd" add -A -N
  git -C "$wd" diff bench-base > "$out/run.diff"
done

echo "Results in $repo/evals/results/. Next: make bench-review"
