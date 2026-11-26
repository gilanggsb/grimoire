#!/usr/bin/env bash
set -u

repo_root="$(git rev-parse --show-toplevel)"
cd "$repo_root" || exit 1

staged_skill_files="$(git diff --cached --name-only --diff-filter=ACMRD -- 'skills/*')"
[ -n "$staged_skill_files" ] || exit 0

failures=0
fail() {
  printf 'FAIL [%s] %s\n' "$1" "$2"
  failures=1
}

skills="$(printf '%s\n' "$staged_skill_files" | awk -F/ 'NF >= 2 { print $2 }' | sort -u)"
max_delta_pct="${GRIMOIRE_MAX_DELTA_PCT:-10}"
added_changelog="$(git diff --cached -- CHANGELOG.md | awk '/^\+\+\+/ { next } /^\+/ { sub(/^\+/, ""); print }')"

for skill in $skills; do
  head_bytes=0
  while IFS= read -r -d '' path; do
    case "$path" in
      skills/"$skill"/SKILL.md|skills/"$skill"/references/*)
        size="$(git cat-file -s "HEAD:$path")"
        head_bytes=$((head_bytes + size))
        ;;
    esac
  done < <(git ls-tree -r -z --name-only HEAD -- "skills/$skill" 2>/dev/null)

  staged_bytes=0
  while IFS= read -r -d '' path; do
    case "$path" in
      skills/"$skill"/SKILL.md|skills/"$skill"/references/*)
        size="$(git cat-file -s ":$path")"
        staged_bytes=$((staged_bytes + size))
        ;;
    esac
  done < <(git ls-files -z -- "skills/$skill")

  delta=$((staged_bytes - head_bytes))
  tokens=$((delta / 4))

  if [ "$head_bytes" -eq 0 ]; then
    printf '%s: %+.0f B, ~%d tok, n/a\n' "$skill" "$delta" "$tokens"
  else
    pct="$(awk -v delta="$delta" -v total="$head_bytes" 'BEGIN { printf "%+.1f", delta * 100 / total }')"
    printf '%s: %+.0f B, ~%d tok, %s%%\n' "$skill" "$delta" "$tokens" "$pct"
  fi

  absolute_delta="$delta"
  [ "$absolute_delta" -ge 0 ] || absolute_delta=$((-absolute_delta))
  if ! printf '%s\n' "$added_changelog" | awk -v expected="$absolute_delta" '
    {
      line = $0
      gsub(/[^[:digit:],]/, " ", line)
      count = split(line, fields, /[[:space:]]+/)
      for (i = 1; i <= count; i++) {
        number = fields[i]
        gsub(/,/, "", number)
        if (number ~ /^[[:digit:]]+$/ && number == expected) {
          found = 1
        }
      }
    }
    END { exit !found }
  '; then
    fail "$skill" "CHANGELOG.md must state the byte delta ($(printf '%+.0f' "$delta") B)"
  fi

  if [ "$head_bytes" -ne 0 ] && awk -v delta="$delta" -v total="$head_bytes" -v limit="$max_delta_pct" 'BEGIN { exit !(delta * 100 / total > limit) }'; then
    fail "$skill" "$pct% exceeds $max_delta_pct%; move detail to references/."
  fi
done

exit "$failures"
