#!/usr/bin/env bash
# Print the release version from the first "## [" heading in CHANGELOG.md.
# Prints nothing for "## [Unreleased]". Exits 1 on a bad or missing heading.
set -eu

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
FILE="${1:-$ROOT/CHANGELOG.md}"

if [ ! -f "$FILE" ]; then
  printf 'release-version: file not found: %s\n' "$FILE" >&2
  exit 1
fi

heading="$(grep -m 1 '^## \[' "$FILE" || true)"
if [ -z "$heading" ]; then
  printf 'release-version: no "## [" heading in %s\n' "$FILE" >&2
  exit 1
fi

if [ "$heading" = "## [Unreleased]" ]; then
  exit 0
fi

semver='[0-9]+\.[0-9]+\.[0-9]+(-[0-9A-Za-z.-]+)?'
if printf '%s\n' "$heading" | grep -Eq "^## \[$semver\] - [0-9]{4}-[0-9]{2}-[0-9]{2}\$"; then
  printf '%s\n' "$heading" | sed 's/^## \[\([^]]*\)\].*$/\1/'
  exit 0
fi

printf 'release-version: bad heading format: %s\n' "$heading" >&2
exit 1
