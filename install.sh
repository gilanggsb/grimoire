#!/usr/bin/env bash
# Links each skill in skills/ into the global skill folders of each tool.
# One folder per skill is linked (not the whole repo), so skills from other
# sources in those folders stay untouched.
#
#   ~/.agents/skills  read by Codex and OpenCode
#   ~/.claude/skills  read by Claude Code (and OpenCode)
#
# Each file in opencode/commands/*.md is also linked into
# ~/.config/opencode/commands/ (OpenCode slash commands), with the same rules:
# existing non-matching files are skipped, stale links are cleaned, and
# --uninstall removes only links that point into this repo.
#
# Usage:
#   ./install.sh               link all skills and OpenCode commands
#   ./install.sh --dry-run     print what would change, change nothing
#   ./install.sh --uninstall   remove only links that point into this repo
#   ./install.sh --init [path] initialize .grimoire/ in target project (default: .)
set -euo pipefail

repo_root="$(cd "$(dirname "$0")" && pwd)"
skills_dir="$repo_root/skills"
targets=("$HOME/.agents/skills" "$HOME/.claude/skills")
commands_src="$repo_root/opencode/commands"
commands_target="$HOME/.config/opencode/commands"

mode="install"
case "${1:-}" in
  "") ;;
  --dry-run) mode="dry-run" ;;
  --uninstall) mode="uninstall" ;;
  --init) mode="init" ;;
  *) echo "Unknown option: $1" >&2; exit 2 ;;
esac

if [ "$mode" = "init" ]; then
  target_dir="${2:-.}"
  if [ ! -d "$target_dir" ]; then
    echo "Not a directory: $target_dir" >&2
    exit 1
  fi
  settings_file="$target_dir/.grimoire/grimoire-settings.json"

  if [ -f "$settings_file" ]; then
    cat "$settings_file"
    exit 0
  fi

  mkdir -p "$target_dir/.grimoire"
  cat <<'EOF' > "$settings_file"
{
  "grimoire": {
    "version": "0.1.0"
  },
  "skills": {
    "task-log": {
      "git": true,
      "max-completed": 5,
      "prune-to": "summary"
    }
  }
}
EOF
  echo "created  $settings_file"
  exit 0
fi

# Never link a skill that breaks the authoring rules.
if [ "$mode" != "uninstall" ]; then
  "$repo_root/scripts/check-skills.sh"
fi

if [ "$mode" = "uninstall" ]; then
  for target_dir in "${targets[@]}"; do
    [ -d "$target_dir" ] || continue
    for link in "$target_dir"/*; do
      [ -L "$link" ] || continue
      target="$(readlink "$link")"
      if [[ "$target" == "$skills_dir"/* ]]; then
        rm "$link"
        echo "removed  $link"
      fi
    done
  done
  if [ -d "$commands_target" ]; then
    for link in "$commands_target"/*; do
      [ -L "$link" ] || continue
      target="$(readlink "$link")"
      if [[ "$target" == "$commands_src"/* ]]; then
        rm "$link"
        echo "removed  $link"
      fi
    done
  fi
  exit 0
fi

# Clean up any stale symlinks pointing into this repo that no longer exist
for target_dir in "${targets[@]}"; do
  [ -d "$target_dir" ] || continue
  for link in "$target_dir"/*; do
    [ -L "$link" ] || continue
    target="$(readlink "$link")"
    if [[ "$target" == "$skills_dir"/* ]] && [ ! -d "$target" ]; then
      if [ "$mode" = "dry-run" ]; then
        echo "would remove stale $link -> $target"
      else
        rm "$link"
        echo "cleaned  $link (stale)"
      fi
    fi
  done
done

for skill_path in "$skills_dir"/*/; do
  [ -d "$skill_path" ] || continue
  skill_path="${skill_path%/}"
  skill="$(basename "$skill_path")"

  for target_dir in "${targets[@]}"; do
    link="$target_dir/$skill"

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

# OpenCode slash commands: clean stale links, then link each command file
if [ -d "$commands_target" ]; then
  for link in "$commands_target"/*; do
    [ -L "$link" ] || continue
    target="$(readlink "$link")"
    if [[ "$target" == "$commands_src"/* ]] && [ ! -e "$target" ]; then
      if [ "$mode" = "dry-run" ]; then
        echo "would remove stale $link -> $target"
      else
        rm "$link"
        echo "cleaned  $link (stale)"
      fi
    fi
  done
fi

for cmd_path in "$commands_src"/*.md; do
  [ -f "$cmd_path" ] || continue
  link="$commands_target/$(basename "$cmd_path")"

  if [ -L "$link" ] && [ "$(readlink "$link")" = "$cmd_path" ]; then
    echo "ok       $link"
    continue
  fi

  if [ -e "$link" ] || [ -L "$link" ]; then
    echo "SKIP     $link exists and is not a link to this repo" >&2
    continue
  fi

  if [ "$mode" = "dry-run" ]; then
    echo "would link $link -> $cmd_path"
  else
    mkdir -p "$commands_target"
    ln -s "$cmd_path" "$link"
    echo "linked   $link -> $cmd_path"
  fi
done

if [ "$mode" = "install" ]; then
  echo "Run ./install.sh --init in your project root to set up per-project settings."
fi
