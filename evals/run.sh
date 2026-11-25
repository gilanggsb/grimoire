#!/usr/bin/env bash
# Runs the benchmark: fresh workdir, agent on evals/prompt.md, grade, diff.
#
# Usage: evals/run.sh <claude|codex|opencode> <with|baseline> [runs]
#
# Results go to evals/results/<stamp>-<tool>-<mode>-<n>/:
#   transcript.jsonl  agent output     grade.json  objective checks
#   run.diff          agent's changes  workdir     path of the workdir
#
# Override the agent command with AGENT_CMD (the prompt is appended as the
# last argument), e.g. AGENT_CMD="claude -p --model sonnet".
# Claude runs ignore user config (--setting-sources project, auto memory off)
# and use BENCH_MODEL (default: sonnet). In mode "with", the skill is copied
# into the workdir (.claude/skills/grimoire) and git-excluded from the diff.
# OpenCode runs ignore user config: XDG_CONFIG_HOME points to an empty temp dir
# (auth stays in XDG_DATA_HOME), OPENCODE_DISABLE_CLAUDE_CODE=1, and --standalone
# (the background service would keep the real config). Model: OPENCODE_MODEL
# (default: opencode's default). In mode "with", the skill is copied into
# .opencode/skills/grimoire and git-excluded from the diff.
set -euo pipefail

repo="$(cd "$(dirname "$0")/.." && pwd)"
tool="${1:?usage: evals/run.sh <claude|codex|opencode> <with|baseline> [runs]}"
mode="${2:?usage: evals/run.sh <tool> <with|baseline> [runs]}"
runs="${3:-1}"
skill_links=("$HOME/.claude/skills/grimoire" "$HOME/.agents/skills/grimoire")

bench_model="${BENCH_MODEL:-sonnet}"
opencode_model="${OPENCODE_MODEL:-}"
oc_model_args=()
[ -z "$opencode_model" ] || oc_model_args=(--model "$opencode_model")

case "$tool" in
  claude) default_cmd=(claude -p --setting-sources project --model "$bench_model"
                       --allowedTools "Read,Edit,Write,Bash,Glob,Grep,Skill"
                       --output-format stream-json --verbose) ;;
  codex) default_cmd=(codex exec --full-auto) ;;
  opencode) default_cmd=(opencode run --standalone --format json ${oc_model_args[@]+"${oc_model_args[@]}"}) ;;
  *) echo "Unknown tool: $tool (claude, codex, opencode)" >&2; exit 2 ;;
esac
if [ -n "${AGENT_CMD:-}" ]; then
  read -r -a agent_cmd <<< "$AGENT_CMD"
else
  agent_cmd=("${default_cmd[@]}")
fi
command -v "${agent_cmd[0]}" >/dev/null || { echo "Not found: ${agent_cmd[0]}" >&2; exit 1; }

# copy_skill <dest-subdir>: real copy of the skill into the workdir, git-excluded.
copy_skill() {
  mkdir -p "$wd/$1"
  cp -R "$repo/skills/grimoire" "$wd/$1/grimoire"
  echo "/${1%%/*}/" >> "$wd/.git/info/exclude"
}

points_here() { [ "$(realpath "$1" 2>/dev/null)" = "$repo/skills/grimoire" ]; }

was_installed=false
for link in "${skill_links[@]}"; do points_here "$link" && was_installed=true; done

case "$mode" in
  with)
    "$repo/install.sh" >/dev/null
    for link in "${skill_links[@]}"; do
      if ! points_here "$link"; then
        echo "Error: $link is not this repo's skill, so the run would not test this version." >&2
        echo "Remove it (or install from this clone) and retry." >&2
        exit 1
      fi
    done
    ;;
  baseline)
    "$repo/install.sh" --uninstall >/dev/null
    # Put this repo's links back afterwards if they were there before.
    if $was_installed; then trap '"$repo/install.sh" >/dev/null' EXIT; fi
    for link in "${skill_links[@]}"; do
      if [ -e "$link" ] || [ -L "$link" ]; then
        echo "Error: $link still exists (installed from another place), so baseline would still use Grimoire." >&2
        echo "Move it out of the way for the baseline runs and retry." >&2
        exit 1
      fi
    done
    ;;
  *) echo "Unknown mode: $mode (with, baseline)" >&2; exit 2 ;;
esac

prompt="$(sed '1,/^---$/d' "$repo/evals/prompt.md" | sed '/./,$!d')"
stamp="$(date +%Y%m%d-%H%M%S)"

for n in $(seq 1 "$runs"); do
  out="$repo/evals/results/$stamp-$tool-$mode-$n"
  mkdir -p "$out"
  wd="$("$repo/evals/setup.sh")"
  echo "$wd" > "$out/workdir"
  if [ "$mode" = with ] && [ "$tool" = claude ]; then copy_skill .claude/skills; fi
  if [ "$mode" = with ] && [ "$tool" = opencode ]; then copy_skill .opencode/skills; fi
  echo "== run $n/$runs: $tool $mode (workdir $wd)"

  if ! (cd "$wd" && { [ "$tool" != claude ] || export CLAUDE_CODE_DISABLE_AUTO_MEMORY=1; } && { [ "$tool" != opencode ] || { cfg="$(mktemp -d)"; trap 'rm -rf "$cfg"' EXIT; export XDG_CONFIG_HOME="$cfg" OPENCODE_DISABLE_CLAUDE_CODE=1; }; } && "${agent_cmd[@]}" "$prompt") > "$out/transcript.jsonl" 2> "$out/agent.stderr"; then
    echo "   agent exited non-zero, see $out/agent.stderr"
  fi

  python3 "$repo/evals/grader/grade.py" "$wd" > "$out/grade.json" 2> "$out/grade.txt" || true
  sed 's/^/   /' "$out/grade.txt"
  git -C "$wd" add -A -N
  git -C "$wd" diff bench-base > "$out/run.diff"
done

echo "Results in $repo/evals/results/. Next: make bench-review"
