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

# The limit covers files that already exist in HEAD: they cost tokens in runs
# that work today. A new reference file loads only at its own step, so it counts
# in the total delta but not in the limit. check-skills.sh caps its size.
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
  existing_bytes=0
  while IFS= read -r -d '' path; do
    case "$path" in
      skills/"$skill"/SKILL.md|skills/"$skill"/references/*)
        size="$(git cat-file -s ":$path")"
        staged_bytes=$((staged_bytes + size))
        if git cat-file -e "HEAD:$path" 2>/dev/null; then
          existing_bytes=$((existing_bytes + size))
        fi
        ;;
    esac
  done < <(git ls-files -z -- "skills/$skill")

  delta=$((staged_bytes - head_bytes))
  tokens=$((delta / 4))
  existing_delta=$((existing_bytes - head_bytes))

  if [ "$head_bytes" -eq 0 ]; then
    printf '%s: %+.0f B, ~%d tok, n/a\n' "$skill" "$delta" "$tokens"
  else
    pct="$(awk -v delta="$delta" -v total="$head_bytes" 'BEGIN { printf "%+.1f", delta * 100 / total }')"
    existing_pct="$(awk -v delta="$existing_delta" -v total="$head_bytes" 'BEGIN { printf "%+.1f", delta * 100 / total }')"
    printf '%s: %+.0f B, ~%d tok, %s%% total; existing files %+.0f B, %s%% (limit %s%%)\n' \
      "$skill" "$delta" "$tokens" "$pct" "$existing_delta" "$existing_pct" "$max_delta_pct"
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

  if [ "$head_bytes" -ne 0 ] && awk -v delta="$existing_delta" -v total="$head_bytes" -v limit="$max_delta_pct" 'BEGIN { exit !(delta * 100 / total > limit) }'; then
    fail "$skill" "existing files $existing_pct% exceeds $max_delta_pct%; cut text or move detail to a new reference file."
  fi
done

exit "$failures"
