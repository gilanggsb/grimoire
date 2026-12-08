#!/usr/bin/env bash
# Links each skill in skills/ into the global skill folders of each tool.
# One folder per skill is linked (not the whole repo), so skills from other
# sources in those folders stay untouched.
#
#   ~/.agents/skills            read by Codex and OpenCode
#   ~/.claude/skills            read by Claude Code (and OpenCode)
#   ~/.gemini/config/skills     read by Antigravity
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
#   ./install.sh --ref <ref>   install a specific tag or branch in remote mode
#                              (or set GRIMOIRE_REF)
#   ./install.sh --init [path] create .grimoire/grimoire-settings.json in the
#                              project (default: .); print it if it exists
set -euo pipefail

# Under `curl ... | bash` the script is not a file, so skip local repo detection.
script_path="${BASH_SOURCE[0]:-}"
if [ -f "$script_path" ]; then
  script_dir="$(dirname "$script_path")"
  if ! repo_root="$(cd "$script_dir" 2>/dev/null && pwd -P)"; then
    echo "Error: cannot access the install script directory: $script_dir" >&2
    exit 1
  fi
else
  repo_root=""
fi
skills_dir="$repo_root/skills"
targets=("$HOME/.agents/skills" "$HOME/.claude/skills" "$HOME/.gemini/config/skills")
commands_src="$repo_root/opencode/commands"
commands_target="$HOME/.config/opencode/commands"

canonical_path() {
  path=$1
  base=$2
  case "$path" in
    /*) ;;
    *) path="$base/$path" ;;
  esac
  path_dir=$(dirname "$path")
  path_name=$(basename "$path")
  canonical_dir=$(cd -P "$path_dir" 2>/dev/null && pwd -P) || return 1
  printf '%s/%s\n' "$canonical_dir" "$path_name"
}

link_points_to() {
  link_path=$1
  expected_path=$2
  link_target=$(readlink "$link_path") || return 1
  resolved_target=$(canonical_path "$link_target" "$(dirname "$link_path")") || return 1
  resolved_expected=$(canonical_path "$expected_path" "$(pwd -P)") || return 1
  [ "$resolved_target" = "$resolved_expected" ]
}

link_points_within() {
  link_path=$1
  expected_root=$2
  link_target=$(readlink "$link_path") || return 1
  resolved_target=$(canonical_path "$link_target" "$(dirname "$link_path")") || return 1
  resolved_root=$(canonical_path "$expected_root" "$(pwd -P)") || return 1
  case "$resolved_target" in
    "$resolved_root"/*) return 0 ;;
    *) return 1 ;;
  esac
}

mode="install"
requested_ref="${GRIMOIRE_REF:-}"
init_target="."
while [ "$#" -gt 0 ]; do
  case "$1" in
    --dry-run) mode="dry-run" ;;
    --uninstall) mode="uninstall" ;;
    --init)
      mode="init"
      if [ "$#" -gt 1 ] && [ "${2#--}" = "$2" ]; then
        init_target="$2"
        shift
      fi
      ;;
    --ref)
      if [ "$#" -lt 2 ]; then
        echo "Error: --ref requires a tag or branch." >&2
        exit 2
      fi
      requested_ref="$2"
      shift
      ;;
    *) echo "Unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done

# Support remote execution (e.g. curl -fsSL ... | bash).
if { [ -z "$repo_root" ] || [ ! -d "$repo_root/skills" ]; } && [ "$mode" != "init" ]; then
  repo_url="https://github.com/gilanggsb/grimoire.git"
  github_url="https://github.com/gilanggsb/grimoire"
  remote_target="${XDG_DATA_HOME:-$HOME/.local/share}/grimoire"

  # Preview and removal modes only inspect an existing checkout; they never use the network.
  if [ "$mode" = "dry-run" ] || [ "$mode" = "uninstall" ]; then
    if [ ! -d "$remote_target/skills" ]; then
      echo "Nothing to do: no existing Grimoire checkout at $remote_target."
      exit 0
    fi
  elif command -v git >/dev/null 2>&1; then
    if [ -d "$remote_target/.git" ]; then
      echo "Fetching Grimoire refs in $remote_target..."
      git -C "$remote_target" fetch --tags origin
    else
      echo "Cloning Grimoire to $remote_target..."
      mkdir -p "$(dirname "$remote_target")"
      git clone --no-checkout "$repo_url" "$remote_target"
    fi

    install_ref="$requested_ref"
    if [ -z "$install_ref" ]; then
      install_ref="$(git -C "$remote_target" tag --list 'v[0-9]*' --sort=-v:refname | sed -n '1p')"
      if [ -z "$install_ref" ]; then
        install_ref="$(git -C "$remote_target" symbolic-ref --short refs/remotes/origin/HEAD 2>/dev/null || true)"
        install_ref="${install_ref#origin/}"
        if [ -z "$install_ref" ]; then
          install_ref="$(git -C "$remote_target" remote show origin | sed -n 's/^[[:space:]]*HEAD branch: //p')"
        fi
        if [ -z "$install_ref" ]; then
          echo "Error: no release tag exists and the default branch could not be determined." >&2
          exit 1
        fi
        echo "Warning: no release tag found; installing the default branch '$install_ref'." >&2
      fi
    fi
    checkout_ref="$install_ref"
    if git -C "$remote_target" rev-parse --verify --quiet "origin/$install_ref^{commit}" >/dev/null; then
      checkout_ref="origin/$install_ref"
    elif ! git -C "$remote_target" rev-parse --verify --quiet "$install_ref^{commit}" >/dev/null; then
      git -C "$remote_target" fetch origin "$install_ref"
      checkout_ref="FETCH_HEAD"
    fi
    echo "Checking out Grimoire ref $install_ref (detached)..."
    git -C "$remote_target" checkout --detach "$checkout_ref"
  elif command -v curl >/dev/null 2>&1 && command -v tar >/dev/null 2>&1; then
    install_ref="$requested_ref"
    if [ -z "$install_ref" ]; then
      latest_url="$(curl -fsSL -o /dev/null -w '%{url_effective}' "$github_url/releases/latest" || true)"
      install_ref="${latest_url##*/}"
      case "$install_ref" in
        v[0-9]*) ;;
        *)
          install_ref="development"
          echo "Warning: no release tag found; installing the default branch '$install_ref'." >&2
          ;;
      esac
    fi
    archive_url="$github_url/archive/$install_ref.tar.gz"
    echo "Downloading Grimoire ref $install_ref to $remote_target..."
    mkdir -p "$remote_target"
    curl -fsSL "$archive_url" | tar -xz --strip-components=1 -C "$remote_target"
  elif [ "$mode" = "install" ]; then
    echo "Error: git or curl+tar is required to install Grimoire remotely." >&2
    exit 1
  fi
  repo_root="$remote_target"
  skills_dir="$repo_root/skills"
  commands_src="$repo_root/opencode/commands"
fi

if [ "$mode" = "init" ]; then
  target_dir="$init_target"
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
      if link_points_within "$link" "$skills_dir"; then
        rm "$link"
        echo "removed  $link"
      fi
    done
  done
  if [ -d "$commands_target" ]; then
    for link in "$commands_target"/*; do
      [ -L "$link" ] || continue
      target="$(readlink "$link")"
      if link_points_within "$link" "$commands_src"; then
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
    if link_points_within "$link" "$skills_dir" && [ ! -d "$link" ]; then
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

    if [ -L "$link" ] && link_points_to "$link" "$skill_path"; then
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
    if link_points_within "$link" "$commands_src" && [ ! -e "$link" ]; then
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

  if [ -L "$link" ] && link_points_to "$link" "$cmd_path"; then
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

if [ "$mode" = "install" ] && [ -d "$repo_root/.githooks" ]; then
  if git_top_level="$(git -C "$repo_root" rev-parse --show-toplevel 2>/dev/null)" && [ "$git_top_level" = "$repo_root" ]; then
    if hooks_path="$(git -C "$repo_root" config --get core.hooksPath 2>/dev/null)" && [ "$hooks_path" = ".githooks" ]; then
      echo "ok       core.hooksPath already .githooks"
    else
      git -C "$repo_root" config core.hooksPath .githooks
      echo "set      core.hooksPath=.githooks"
    fi
  fi
fi

if [ "$mode" = "install" ]; then
  echo "Run ./install.sh --init in your project root to set up per-project settings."
fi
