#!/usr/bin/env bash
# Links each skill in skills/ into the global skill folders of each tool.
# One folder per skill is linked (not the whole repo), so skills from other
# sources in those folders stay untouched.
#
#   ~/.agents/skills  read by Codex and OpenCode
#   ~/.claude/skills  read by Claude Code (and OpenCode)
#
# Usage:
#   ./install.sh               link all skills
#   ./install.sh --dry-run     print what would change, change nothing
#   ./install.sh --uninstall   remove only links that point into this repo
set -euo pipefail

repo_root="$(cd "$(dirname "$0")" && pwd)"
skills_dir="$repo_root/skills"
targets=("$HOME/.agents/skills" "$HOME/.claude/skills")

mode="install"
case "${1:-}" in
  "") ;;
  --dry-run) mode="dry-run" ;;
  --uninstall) mode="uninstall" ;;
  *) echo "Unknown option: $1" >&2; exit 2 ;;
esac

# Never link a skill that breaks the authoring rules.
if [ "$mode" != "uninstall" ]; then
  "$repo_root/scripts/check-skills.sh"
fi

for skill_path in "$skills_dir"/*/; do
  [ -d "$skill_path" ] || continue
  skill_path="${skill_path%/}"
  skill="$(basename "$skill_path")"

  for target_dir in "${targets[@]}"; do
    link="$target_dir/$skill"

    if [ "$mode" = "uninstall" ]; then
      if [ -L "$link" ] && [ "$(readlink "$link")" = "$skill_path" ]; then
        rm "$link"
        echo "removed  $link"
      fi
      continue
    fi

    if [ -L "$link" ] && [ "$(readlink "$link")" = "$skill_path" ]; then
      echo "ok       $link"
      continue
    fi

    # Something else already uses this name. Overwriting it could destroy a
    # skill from another source, so stop here and let a human decide.
    if [ -e "$link" ] || [ -L "$link" ]; then
      echo "SKIP     $link exists and is not a link to this repo" >&2
      continue
    fi

    if [ "$mode" = "dry-run" ]; then
      echo "would link $link -> $skill_path"
    else
      mkdir -p "$target_dir"
      ln -s "$skill_path" "$link"
      echo "linked   $link -> $skill_path"
    fi
  done
done
