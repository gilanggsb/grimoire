#!/usr/bin/env bash
# Scores every result in evals/results/ that has no review.md yet, with a
# separate agent and evals/reviewer-prompt.md. Writes review.md per result.
#
# Override the reviewer command with REVIEW_CMD (the prompt is appended as the
# last argument). Otherwise REVIEW_TOOL selects claude (default) or opencode.
# Claude blocks skills; OpenCode runs with isolated config and working dirs.
set -euo pipefail

repo="$(cd "$(dirname "$0")/.." && pwd)"
fixture="${1:-${FIXTURE:-pricing}}"
fixture_dir="$repo/evals/fixtures/$fixture"
[ -f "$fixture_dir/rubric.md" ] || { echo "Unknown fixture: $fixture" >&2; exit 2; }
review_tool="${REVIEW_TOOL:-claude}"
review_tmp=""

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

if [ -n "${REVIEW_CMD:-}" ]; then
  read -r -a review_cmd <<< "$REVIEW_CMD"
else
  model_args=()
  [ -z "${REVIEW_MODEL:-}" ] || model_args=(--model "$REVIEW_MODEL")
  case "$review_tool" in
    claude)
      # `=` form: these flags are variadic, so a space-separated value would eat the prompt.
      review_cmd=(claude -p --allowedTools=Read --disallowedTools=Skill ${model_args[@]+"${model_args[@]}"})
      ;;
    opencode)
      review_cmd=(opencode run --standalone ${model_args[@]+"${model_args[@]}"})
      review_tmp="$(mktemp -d "${TMPDIR:-/tmp}/grimoire-review.XXXXXX")"
      trap 'rm -rf "$review_tmp"' EXIT
      mkdir -p "$review_tmp/workdir" "$review_tmp/config"
      write_oc_providers "$review_tmp/config"
      ;;
    codex|agy|antigravity)
      echo "REVIEW_TOOL=$review_tool is not supported: its reviewer skills cannot be isolated without also hiding required user configuration." >&2
      exit 2
      ;;
    *)
      echo "Unknown REVIEW_TOOL: $review_tool (claude, opencode)" >&2
      exit 2
      ;;
  esac
fi
command -v "${review_cmd[0]}" >/dev/null || { echo "Not found: ${review_cmd[0]}" >&2; exit 1; }

shopt -s nullglob
for out in "$repo"/evals/results/*/; do
  out="${out%/}"
  case "$(basename "$out")" in
    *-"$fixture"-*) ;;
    *) continue ;;
  esac
  [ -f "$out/review.md" ] && continue
  [ -f "$out/grade.json" ] || continue
  case "$out" in
    *-baseline-*) condition="baseline" ;;
    *) condition="with-grimoire" ;;
  esac
  echo "== reviewing $(basename "$out") ($condition)"

  prompt="$(sed '1,/^---$/d' "$repo/evals/reviewer-prompt.md" | sed "s/<with-grimoire | baseline>/$condition/")

Fixture: $fixture
Files for this run (read them with your file tool):
- Rubric: $fixture_dir/rubric.md
- Objective checks: $out/grade.json
- Diff: $out/run.diff
- Transcript: $out/transcript.jsonl"
  if [ -f "$fixture_dir/reviewer-notes.md" ]; then
    prompt="$prompt
- Fixture reviewer notes: $fixture_dir/reviewer-notes.md"
  fi
  if [ -f "$out/transcript-phase2.jsonl" ]; then
    prompt="$prompt
- Phase 2 transcript (second session; it holds the final report): $out/transcript-phase2.jsonl"
  fi
  if [ -f "$out/transcript-turn2.jsonl" ]; then
    prompt="$prompt
- Turn 2 transcript (second message in the same session; it holds the final reply): $out/transcript-turn2.jsonl"
  fi
  if [ -f "$out/run-phase1.diff" ]; then
    prompt="$prompt
- Phase 1 diff: $out/run-phase1.diff"
  fi
  if [ -s "$out/agent.stderr" ]; then
    prompt="$prompt
- Agent stderr (may hold the tool trace): $out/agent.stderr"
  fi
  if [ -s "$out/agent-phase2.stderr" ]; then
    prompt="$prompt
- Phase 2 agent stderr: $out/agent-phase2.stderr"
  fi
  if [ -z "${REVIEW_CMD:-}" ] && [ "$review_tool" != claude ]; then
    prompt="$prompt
Read-only review: only read the listed files; do not edit or create files."
  fi

  review_cwd="$out"
  if [ -n "$review_tmp" ]; then review_cwd="$review_tmp/workdir"; fi
  if ! (cd "$review_cwd" && { [ -z "$review_tmp" ] || export XDG_CONFIG_HOME="$review_tmp/config" OPENCODE_DISABLE_CLAUDE_CODE=1; } && "${review_cmd[@]}" "$prompt") > "$out/review.md.tmp" 2> "$out/review.stderr"; then
    echo "   reviewer failed, see $out/review.stderr"
    rm -f "$out/review.md.tmp"
    continue
  fi
  mv "$out/review.md.tmp" "$out/review.md"
  grep -E '^(Total|Verdict):' "$out/review.md" | sed 's/^/   /' || true
done

echo "Next: make bench-summary"
