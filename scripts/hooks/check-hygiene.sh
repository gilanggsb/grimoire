#!/usr/bin/env bash
set -u

repo_root="$(git rev-parse --show-toplevel)"
cd "$repo_root" || exit 1

staged_files="$(git -c core.quotePath=false diff --cached --name-only --diff-filter=ACMR)"
[ -n "$staged_files" ] || exit 0

failures=0
fail() {
  printf 'FAIL [hygiene] %s:%s %s\n' "$1" "$2" "$3"
  failures=1
}

temp_dir=""
cleanup() {
  if [ -n "$temp_dir" ] && [ -d "$temp_dir" ]; then
    rm -r "$temp_dir"
  fi
}
trap cleanup EXIT

has_shell_scripts=0
while IFS= read -r path; do
  case "$path" in
    skills/*)
      mode="$(git ls-files -s -- "$path" | awk 'NR == 1 { print $1 }')"
      if [ "$mode" = "120000" ]; then
        fail "$path" 1 "symlink is not allowed under skills/"
      fi

      if git diff --cached --numstat -- "$path" | awk '$1 == "-" && $2 == "-" { found = 1 } END { exit !found }'; then
        fail "$path" 1 "binary file is not allowed under skills/"
      fi

      if ! printf '%s\n' "$path" | awk '
        /^skills\/[^\/]+\/SKILL[.]md$/ { valid = 1 }
        /^skills\/[^\/]+\/references\/.+$/ { valid = 1 }
        END { exit !valid }
      '; then
        fail "$path" 1 "invalid skills/ layout"
      fi
      ;;
  esac

  case "$path" in
    *.sh) has_shell_scripts=1 ;;
  esac
done <<EOF
$staged_files
EOF

if ! git -c core.quotePath=false diff --cached -U0 --no-color | awk '
  function report(reason) {
    printf "FAIL [hygiene] %s:%d %s\n", file, line_number, reason
    failed = 1
  }
  BEGIN {
    aws_pattern = "AKIA" # hygiene:allow
    github_pattern = "gh[pousr]_" # hygiene:allow
    sk_pattern = "sk-" # hygiene:allow
    for (i = 0; i < 16; i++) aws_pattern = aws_pattern "[0-9A-Z]"
    for (i = 0; i < 36; i++) github_pattern = github_pattern "[A-Za-z0-9]"
    for (i = 0; i < 20; i++) sk_pattern = sk_pattern "[A-Za-z0-9_-]"
    sk_pattern = sk_pattern "[A-Za-z0-9_-]*"
    generic_prefix = "(api[_-]?key|secret|token|password)[[:space:]]*[:=][[:space:]]*"
    generic_double = "\""
    generic_single = "\047"
    for (i = 0; i < 8; i++) {
      generic_double = generic_double "[^\"]"
      generic_single = generic_single "[^\047]"
    }
    generic_double = generic_double "[^\"]*"
    generic_single = generic_single "[^\047]*"
  }
  /^\+\+\+ b\// {
    file = substr($0, 7)
    sub(/\t.*$/, "", file)
    next
  }
  /^@@ / {
    if (match($0, / \+[0-9]+/)) {
      next_line = substr($0, RSTART + 2, RLENGTH - 2) + 0
      in_hunk = 1
    }
    next
  }
  in_hunk && /^\+/ && !/^\+\+\+/ {
    line_number = next_line
    next_line++
    line = substr($0, 2)

    if (index(line, "hygiene:allow")) {
      next
    }

    if (line ~ aws_pattern) report("possible AWS access key")
    if (line ~ /-----BEGIN .*PRIVATE KEY-----/) report("possible private key block") # hygiene:allow
    if (line ~ github_pattern) report("possible GitHub token")
    if (line ~ sk_pattern) report("possible sk- token")
    if (line ~ /xox[baprs]-/) report("possible Slack token") # hygiene:allow

    lower = tolower(line)
    # Bench fixture patches plant fake secrets on purpose; skip only the generic check there.
    if (file !~ /^evals\/fixtures\/[^\/]+\/[^\/]+\.patch$/ && (lower ~ (generic_prefix generic_double) || lower ~ (generic_prefix generic_single))) {
      report("possible generic secret")
    }

    if (file ~ /^skills\//) {
      email_pattern = "[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z][A-Za-z]+"
      if (line ~ email_pattern) report("possible email address")
      if (line ~ /\/Users\/[^\/[:space:]]+\//) report("possible /Users/<name>/ path") # hygiene:allow
      if (line ~ /\/home\/[^\/[:space:]]+\//) report("possible /home/<name>/ path") # hygiene:allow
    }

    if (line ~ /[ \t]$/) report("trailing whitespace")
    if (line ~ /^(<<<<<<<|=======$|>>>>>>>)/) report("conflict marker")
    next
  }
  END { exit failed }
'; then
  failures=1
fi

if [ "$has_shell_scripts" -eq 1 ]; then
  if command -v shellcheck >/dev/null 2>&1; then
    temp_dir="$(mktemp -d "${TMPDIR:-/tmp}/check-hygiene.XXXXXX")" || exit 1
    while IFS= read -r path; do
      case "$path" in
        *.sh)
          temp_file="$temp_dir/$(basename "$path")"
          git show ":$path" > "$temp_file"
          shellcheck_output="$temp_dir/shellcheck.out"
          if ! shellcheck -S error -f gcc "$temp_file" > "$shellcheck_output" 2>&1; then
            while IFS= read -r finding; do
              line_number="$(printf '%s\n' "$finding" | sed -n 's/^[^:]*:\([0-9][0-9]*\):[0-9][0-9]*: .*/\1/p')"
              code="$(printf '%s\n' "$finding" | sed -n 's/.*\[\(SC[0-9][0-9]*\)\]$/\1/p')"
              message="$(printf '%s\n' "$finding" | sed 's/^[^:]*:[0-9][0-9]*:[0-9][0-9]*: [^:]*: //' | sed 's/ \[SC[0-9][0-9]*\]$//')"
              if [ -n "$line_number" ] && [ -n "$code" ]; then
                fail "$path" "$line_number" "shellcheck $code: $message"
              fi
            done < "$shellcheck_output"
          fi
          ;;
      esac
    done <<EOF
$staged_files
EOF
  else
    printf 'WARN [hygiene] shellcheck not installed, skipped *.sh lint.\n'
  fi
fi

exit "$failures"
