#!/usr/bin/env bash
# Scores every result in evals/results/ that has no review.md yet, with a
# separate agent and evals/reviewer-prompt.md. Writes review.md per result.
#
# Override the reviewer command with REVIEW_CMD (the prompt is appended as the
# last argument). The default blocks skills so Grimoire cannot bias the score.
set -euo pipefail

repo="$(cd "$(dirname "$0")/.." && pwd)"
fixture="${1:-${FIXTURE:-pricing}}"
fixture_dir="$repo/evals/fixtures/$fixture"
[ -f "$fixture_dir/rubric.md" ] || { echo "Unknown fixture: $fixture" >&2; exit 2; }
if [ -n "${REVIEW_CMD:-}" ]; then
  read -r -a review_cmd <<< "$REVIEW_CMD"
else
  # `=` form: these flags are variadic, so a space-separated value would eat the prompt.
  review_cmd=(claude -p --allowedTools=Read --disallowedTools=Skill)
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
  if [ -s "$out/agent.stderr" ]; then
    prompt="$prompt
- Agent stderr (may hold the tool trace): $out/agent.stderr"
  fi

  if ! (cd "$out" && "${review_cmd[@]}" "$prompt") > "$out/review.md.tmp" 2> "$out/review.stderr"; then
    echo "   reviewer failed, see $out/review.stderr"
    rm -f "$out/review.md.tmp"
    continue
  fi
  mv "$out/review.md.tmp" "$out/review.md"
  grep -E '^(Total|Verdict):' "$out/review.md" | sed 's/^/   /' || true
done

echo "Next: make bench-summary"
