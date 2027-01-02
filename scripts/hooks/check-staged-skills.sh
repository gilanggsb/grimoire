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

if ! "$repo_root/scripts/check-skills.sh"; then
  failures=1
fi

# Parse the staged frontmatter as YAML too: the index can differ from the
# working tree. check-skills.sh above already warned or failed if PyYAML is missing.
yaml_parse=0
if command -v python3 >/dev/null 2>&1 && python3 -c 'import yaml' 2>/dev/null; then
  yaml_parse=1
fi

changelog_staged=0
if git diff --cached --name-only --diff-filter=ACMR -- CHANGELOG.md | grep -q .; then
  changelog_staged=1
fi

skills="$(printf '%s\n' "$staged_skill_files" | awk -F/ 'NF >= 2 { print $2 }' | sort -u)"

for skill in $skills; do
  skill_file="skills/$skill/SKILL.md"

  if [ "$changelog_staged" -eq 0 ]; then
    fail "$skill" "CHANGELOG.md must be staged"
  fi

  if git cat-file -e "HEAD:$skill_file" 2>/dev/null; then
    if ! git cat-file -e ":$skill_file" 2>/dev/null; then
      fail "$skill" "staged SKILL.md is missing"
      continue
    fi

    head_version="$(git show "HEAD:$skill_file" | awk '
      NR == 1 && $0 != "---" { exit }
      NR > 1 && $0 == "---" { exit }
      /^[[:space:]]+version:[[:space:]]*/ {
        sub(/^[[:space:]]+version:[[:space:]]*/, "")
        gsub(/^['\''"]|['\''"]$/, "")
        print
        exit
      }
    ')"
    staged_version="$(git show ":$skill_file" | awk '
      NR == 1 && $0 != "---" { exit }
      NR > 1 && $0 == "---" { exit }
      /^[[:space:]]+version:[[:space:]]*/ {
        sub(/^[[:space:]]+version:[[:space:]]*/, "")
        gsub(/^['\''"]|['\''"]$/, "")
        print
        exit
      }
    ')"

    if [ -z "$staged_version" ]; then
      fail "$skill" "staged metadata.version is missing"
    elif [ "$staged_version" = "$head_version" ]; then
      fail "$skill" "metadata.version must differ from HEAD ('$head_version')"
    fi
  elif ! git cat-file -e ":$skill_file" 2>/dev/null; then
    fail "$skill" "new skill must stage SKILL.md"
    continue
  fi

  git show ":$skill_file" | awk -v skill="$skill" '
    function fail(reason) {
      printf "FAIL [%s] %s\n", skill, reason
      failed = 1
    }
    NR == 1 {
      if ($0 != "---") {
        fail("staged SKILL.md must start with frontmatter")
        exit
      }
      next
    }
    $0 == "---" {
      found_end = 1
      exit
    }
    /^[[:space:]]*$/ { next }
    /^[^[:space:]][^:]*:/ {
      key = $0
      sub(/:.*/, "", key)
      if (key != "name" && key != "description" && key != "license" && key != "metadata") {
        fail("frontmatter field '\''" key "'\'' is not allowed")
      }
      in_metadata = (key == "metadata")
      next
    }
    /^[[:space:]]+[^[:space:]][^:]*:/ {
      key = $0
      sub(/^[[:space:]]+/, "", key)
      sub(/:.*/, "", key)
      if (!in_metadata || key != "version") {
        fail("frontmatter field '\''" key "'\'' is not allowed")
      }
      next
    }
    {
      fail("invalid frontmatter syntax")
    }
    END {
      if (!found_end) {
        fail("staged SKILL.md frontmatter is not closed")
      }
      exit failed
    }
  ' || failures=1

  if [ "$yaml_parse" -eq 1 ]; then
    while IFS= read -r yaml_problem; do
      [ -n "$yaml_problem" ] && fail "$skill" "staged ${yaml_problem#"-: "}"
    done < <(git show ":$skill_file" | python3 "$repo_root/scripts/check-frontmatter.py" - || true)
  fi
done

exit "$failures"
