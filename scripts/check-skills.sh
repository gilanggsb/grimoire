#!/usr/bin/env bash
# Checks every skill in skills/ against the authoring rules in AGENTS.md.
# Run it before committing a skill and before installing. Exit code 1 means
# at least one rule failed; each failure is printed with the skill name.
set -euo pipefail

script_dir="$(cd "$(dirname "$0")" && pwd)"
repo_root="${1:-$(cd "$script_dir/.." && pwd)}"
skills_dir="$repo_root/skills"

# Count characters under an available UTF-8 locale rather than relying on the
# caller's locale (Bash ${#value} counts bytes in single-byte locales).
utf8_locale=""
for locale_name in C.UTF-8 en_US.UTF-8 UTF-8; do
  if LC_ALL="$locale_name" locale charmap 2>/dev/null | grep -Eiq '^UTF-?8$'; then
    utf8_locale="$locale_name"
    break
  fi
done
if [ -z "$utf8_locale" ]; then
  echo 'WARN [check-skills] no UTF-8 locale available; description limits use byte length'
fi

# SKILL.md is loaded in full when a skill is invoked, so it must stay small.
# Detail belongs in references/.
max_skill_bytes=10000
# Each reference file is read whole, so keep it small too.
max_reference_bytes=8000
# The Agent Skills spec caps description at 1024 characters.
max_description_chars=1024

failures=0

fail() {
  echo "FAIL [$1] $2"
  failures=$((failures + 1))
}

# The line checks below cannot tell valid YAML from invalid YAML, so a real
# parser checks each frontmatter block too. It needs python3 with PyYAML; CI
# sets GRIMOIRE_REQUIRE_YAML=1 so a missing parser fails instead of skipping.
yaml_checker="$script_dir/check-frontmatter.py"
yaml_parse=0
if command -v python3 >/dev/null 2>&1 && python3 -c 'import yaml' 2>/dev/null; then
  yaml_parse=1
elif [ "${GRIMOIRE_REQUIRE_YAML:-0}" = "1" ]; then
  fail "check-skills" "python3 with PyYAML is required to parse frontmatter"
else
  echo 'WARN [check-skills] python3 with PyYAML not found; frontmatter is not parsed as YAML'
fi

# Prints one frontmatter field (single-line value) from a SKILL.md file.
# Frontmatter is the block between the first two "---" lines.
frontmatter_field() {
  local file="$1" field="$2"
  awk -v field="$field" '
    NR == 1 && $0 != "---" { exit }
    NR > 1 && $0 == "---" { exit }
    NR > 1 && index($0, field ":") == 1 {
      sub("^" field ":[ ]*", "")
      # Drop one pair of matching outer quotes from a quoted scalar.
      if ($0 ~ /^".*"$/ || $0 ~ /^'\''.*'\''$/) $0 = substr($0, 2, length($0) - 2)
      print
      exit
    }
  ' "$file"
}

metadata_version() {
  local file="$1"
  awk '
    NR == 1 && $0 != "---" { exit }
    NR > 1 && $0 == "---" { exit }
    /^metadata:[ ]*$/ { in_metadata = 1; next }
    in_metadata && /^[^ ]/ { exit }
    in_metadata && /^  version:[ ]*/ {
      sub(/^  version:[ ]*/, "")
      gsub(/^['\''"]|['\''"]$/, "")
      print
      exit
    }
  ' "$file"
}

for skill_path in "$skills_dir"/*/; do
  [ -d "$skill_path" ] || continue
  skill="$(basename "$skill_path")"
  skill_file="$skill_path/SKILL.md"

  if [ ! -f "$skill_file" ]; then
    fail "$skill" "missing SKILL.md"
    continue
  fi

  if [ "$(head -n 1 "$skill_file")" != "---" ]; then
    fail "$skill" "SKILL.md must start with a --- frontmatter line"
  fi

  if [ "$yaml_parse" -eq 1 ]; then
    while IFS= read -r yaml_problem; do
      [ -n "$yaml_problem" ] && fail "$skill" "${yaml_problem#"$skill_file: "}"
    done < <(python3 "$yaml_checker" "$skill_file" || true)
  fi

  invalid_keys="$(awk '
    NR == 1 && $0 != "---" { exit }
    NR > 1 && $0 == "---" { exit }
    NR == 1 { next }
    /^[^ ]+:/ {
      key = $0
      sub(/:.*/, "", key)
      if (key !~ /^(name|description|license|metadata)$/) print "top-level " key
      in_metadata = (key == "metadata")
      next
    }
    in_metadata && /^[[:space:]]+[^[:space:]][^:]*:/ {
      key = $0
      sub(/^[[:space:]]+/, "", key)
      sub(/:.*/, "", key)
      if (key != "version") print "metadata." key
      next
    }
    /^[^ ]/ { in_metadata = 0 }
  ' "$skill_file")"
  if [ -n "$invalid_keys" ]; then
    while IFS= read -r invalid_key; do
      fail "$skill" "frontmatter key '$invalid_key' is not allowed"
    done <<EOF
$invalid_keys
EOF
  fi

  name="$(frontmatter_field "$skill_file" name)"
  description="$(frontmatter_field "$skill_file" description)"
  version="$(metadata_version "$skill_file")"

  if [ "$name" != "$skill" ]; then
    fail "$skill" "frontmatter name '$name' must match folder name '$skill'"
  fi

  # Same rule as the Agent Skills spec: lowercase letters, digits, single hyphens.
  if ! [[ "$skill" =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]] || [ "${#skill}" -gt 64 ]; then
    fail "$skill" "name must be 1-64 chars of a-z, 0-9, and single hyphens"
  fi

  if [ -z "$version" ]; then
    fail "$skill" "metadata.version is missing"
  elif ! [[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
    fail "$skill" "metadata.version '$version' must use X.Y.Z"
  fi

  if [ -z "$description" ]; then
    fail "$skill" "description is missing or not on a single line"
  else
    if [ -n "$utf8_locale" ]; then
      description_chars="$(printf '%s' "$description" | LC_ALL="$utf8_locale" wc -m | tr -d ' ')"
    else
      description_chars="${#description}"
    fi
    if [ "$description_chars" -gt "$max_description_chars" ]; then
      fail "$skill" "description is $description_chars chars (max $max_description_chars)"
    fi
    if [[ "$description" != *"Use when"* ]]; then
      fail "$skill" "description must contain 'Use when'"
    fi
    if [[ "$description" != *"Not for"* ]]; then
      fail "$skill" "description must contain 'Not for'"
    fi
  fi

  size="$(wc -c < "$skill_file" | tr -d ' ')"
  if [ "$size" -gt "$max_skill_bytes" ]; then
    fail "$skill" "SKILL.md is $size bytes (max $max_skill_bytes); move detail to references/"
  fi

  # Symlinks inside a skill can create cycles that hang some tools.
  if [ -n "$(find "$skill_path" -type l)" ]; then
    fail "$skill" "skill folder must not contain symlinks"
  fi

  # SKILL.md is the router: each Markdown reference needs a route line. The
  # simple heuristic accepts a line containing the path plus Read/when/for, or
  # any Markdown table row containing the path; this matches current routers.
  if [ -d "$skill_path/references" ]; then
    for ref in "$skill_path"/references/*; do
      [ -f "$ref" ] || continue
      ref_name="references/$(basename "$ref")"
      case "$ref" in
        *.md)
          if ! awk -v ref="$ref_name" '
            index($0, ref) && ($0 ~ /(^|[^[:alpha:]])([Rr]ead|[Ww]hen|[Ff]or)([^[:alpha:]]|$)/ || $0 ~ /^\|.*\|/) { found = 1 }
            END { exit !found }
          ' "$skill_file"; then
            fail "$skill" "$ref_name has no when-to-read route in SKILL.md"
          fi
          ;;
      esac
      ref_size="$(wc -c < "$ref" | tr -d ' ')"
      if [ "$ref_size" -gt "$max_reference_bytes" ]; then
        fail "$skill" "$ref_name is $ref_size bytes (max $max_reference_bytes); split it by topic"
      fi
    done
  fi

  # The reverse: every reference SKILL.md names must exist, or the route is dead.
  # A path with a skill folder in front (grimoire/references/x.md) names another
  # skill's file and must exist there.
  for ref_name in $(grep -oE '(^|[^A-Za-z0-9._/-])references/[A-Za-z0-9._-]+\.md' "$skill_file" | grep -oE 'references/.*' | sort -u); do
    if [ ! -f "$skill_path/$ref_name" ]; then
      fail "$skill" "SKILL.md names $ref_name, but the file does not exist"
    fi
  done
  for ref_name in $(grep -oE '[a-z0-9-]+/references/[A-Za-z0-9._-]+\.md' "$skill_file" | sort -u); do
    if [ ! -f "$skills_dir/$ref_name" ]; then
      fail "$skill" "SKILL.md names $ref_name, but no skill has that file"
    fi
  done
done

# Verify that install.sh init defaults match the documented task-log defaults
install_script="$repo_root/install.sh"
pk_skill="$skills_dir/grimoire/references/task-log.md"
pk_maint="$skills_dir/grimoire/references/task-log-maintenance.md"

init_git="" init_max="" init_prune=""
if [ -f "$install_script" ]; then
  init_git="$(sed -n '/"task-log"/,/}/p' "$install_script" | grep '"git":' | awk '{print $2}' | tr -d ',')"
  init_max="$(sed -n '/"task-log"/,/}/p' "$install_script" | grep '"max-completed":' | awk '{print $2}' | tr -d ',')"
  init_prune="$(sed -n '/"task-log"/,/}/p' "$install_script" | grep '"prune-to":' | awk '{print $2}' | tr -d '",')"
fi

if [ -f "$install_script" ] && [ -f "$pk_skill" ] && [ -f "$pk_maint" ]; then
  if [ "$init_git" != "true" ] || ! grep -qF '`git`: `true` (default)' "$pk_maint"; then
    fail "grimoire" "install.sh init default git='$init_git' does not match task-log-maintenance.md"
  fi

  if [ -z "$init_max" ] || ! grep -qF "Default \`max-completed\` is $init_max" "$pk_skill" || ! grep -qF "\`max-completed\`: default $init_max" "$pk_maint"; then
    fail "grimoire" "install.sh init default max-completed='$init_max' does not match task-log.md/task-log-maintenance.md"
  fi

  if [ -z "$init_prune" ] || ! grep -qF "\`prune-to\`: \`$init_prune\` (default)" "$pk_maint"; then
    fail "grimoire" "install.sh init default prune-to='$init_prune' does not match task-log-maintenance.md"
  fi
fi

# The grimoire init reference must carry the same task-log defaults as install.sh.
gr_settings="$skills_dir/grimoire/references/settings.md"
if [ -f "$install_script" ] && [ -f "$gr_settings" ]; then
  ref_block="$(sed -n '/"task-log"/,/}/p' "$gr_settings")"
  ref_git="$(echo "$ref_block" | grep '"git":' | awk '{print $2}' | tr -d ',')"
  ref_max="$(echo "$ref_block" | grep '"max-completed":' | awk '{print $2}' | tr -d ',')"
  ref_prune="$(echo "$ref_block" | grep '"prune-to":' | awk '{print $2}' | tr -d '",')"

  if [ -z "$ref_git" ] || [ "$ref_git" != "$init_git" ]; then
    fail "grimoire" "settings.md git='$ref_git' does not match install.sh '$init_git'"
  fi
  if [ -z "$ref_max" ] || [ "$ref_max" != "$init_max" ]; then
    fail "grimoire" "settings.md max-completed='$ref_max' does not match install.sh '$init_max'"
  fi
  if [ -z "$ref_prune" ] || [ "$ref_prune" != "$init_prune" ]; then
    fail "grimoire" "settings.md prune-to='$ref_prune' does not match install.sh '$init_prune'"
  fi
fi

# Each opencode command needs frontmatter, a description, and a real skill name.
for cmd_file in "$repo_root"/opencode/commands/*.md; do
  [ -f "$cmd_file" ] || continue
  cmd_label="opencode/$(basename "$cmd_file")"

  if [ "$(head -n 1 "$cmd_file")" != "---" ]; then
    fail "$cmd_label" "must start with a --- frontmatter line"
  fi

  if [ -z "$(frontmatter_field "$cmd_file" description)" ]; then
    fail "$cmd_label" "description is missing or empty"
  fi

  names_skill=0
  for skill_path in "$skills_dir"/*/; do
    [ -d "$skill_path" ] || continue
    # Count only a backticked name, never a substring or bare word.
    sk="$(basename "$skill_path")"
    if grep -qF "\`$sk\`" "$cmd_file"; then
      names_skill=1
      break
    fi
  done
  if [ "$names_skill" -eq 0 ]; then
    fail "$cmd_label" "names no existing skill under skills/"
  fi
done

# Validate grimoire sub-commands: names come from the first column of the
# Commands table in SKILL.md.
gr_dir="$skills_dir/grimoire"
if [ -f "$gr_dir/SKILL.md" ]; then
  subcmds="$(grep -E '^\| *`' "$gr_dir/SKILL.md" | sed -E 's/^\| *`([^`]*)`.*/\1/' || true)"
  if [ -z "$subcmds" ]; then
    fail "grimoire" "no sub-commands found in SKILL.md"
  fi
  for sub in $subcmds; do
    ref="references/$sub.md"
    [ "$sub" = "init" ] && ref="references/settings.md"
    if [ ! -f "$gr_dir/$ref" ]; then
      fail "grimoire" "sub-command $sub has no $ref"
    fi
  done

  # Every sub-command-like name in the opencode command must be a real one.
  cmd_file="$repo_root/opencode/commands/grimoire.md"
  if [ -f "$cmd_file" ]; then
    for name in $(grep -oE '`[a-z][a-z0-9-]*`' "$cmd_file" | tr -d '`' | sort -u); do
      [ "$name" = "grimoire" ] && continue
      if ! echo "$subcmds" | grep -qxF "$name"; then
        fail "opencode/grimoire.md" "\`$name\` is not a grimoire sub-command"
      fi
    done
  fi
fi

# Print size and estimated token table per skill
printf "\n%-24s %10s %10s %10s %12s\n" "Skill" "SKILL.md" "References" "Total" "Est. Tokens"
printf "%-24s %10s %10s %10s %12s\n" "------------------------" "----------" "----------" "----------" "------------"

for skill_path in "$skills_dir"/*/; do
  [ -d "$skill_path" ] || continue
  skill="$(basename "$skill_path")"
  skill_file="$skill_path/SKILL.md"
  [ -f "$skill_file" ] || continue

  skill_bytes="$(wc -c < "$skill_file" | tr -d ' ')"
  ref_total_bytes=0
  if [ -d "$skill_path/references" ]; then
    for ref in "$skill_path"/references/*; do
      [ -f "$ref" ] || continue
      ref_size="$(wc -c < "$ref" | tr -d ' ')"
      ref_total_bytes=$((ref_total_bytes + ref_size))
    done
  fi
  total_bytes=$((skill_bytes + ref_total_bytes))
  est_tokens=$((total_bytes / 4))
  printf "%-24s %8d B %8d B %8d B %12d\n" "$skill" "$skill_bytes" "$ref_total_bytes" "$total_bytes" "$est_tokens"
done
printf "\n"

if [ "$failures" -gt 0 ]; then
  echo "$failures check(s) failed."
  exit 1
fi
echo "All skills passed."
