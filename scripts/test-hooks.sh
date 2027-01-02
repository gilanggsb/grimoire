#!/usr/bin/env bash
set -u

unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE

SRC="$(cd "$(dirname "$0")/.." && pwd)"
TMP_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/test-hooks.XXXXXX")"
trap 'rm -rf "$TMP_ROOT"' EXIT

PASSES=0
FAILS=0
REPO=""

indent_output() {
  sed 's/^/  /' "$1"
}

expect_pass() {
  name="$1"
  shift
  output="$TMP_ROOT/output.$((PASSES + FAILS + 1))"
  (cd "$REPO" && "$@") >"$output" 2>&1
  status=$?
  if [ "$status" -eq 0 ]; then
    printf 'PASS %s\n' "$name"
    PASSES=$((PASSES + 1))
  else
    printf 'FAIL %s\n' "$name"
    indent_output "$output"
    FAILS=$((FAILS + 1))
  fi
}

expect_fail() {
  name="$1"
  shift
  output="$TMP_ROOT/output.$((PASSES + FAILS + 1))"
  (cd "$REPO" && "$@") >"$output" 2>&1
  status=$?
  if [ "$status" -ne 0 ]; then
    printf 'PASS %s\n' "$name"
    PASSES=$((PASSES + 1))
  else
    printf 'FAIL %s\n' "$name"
    indent_output "$output"
    FAILS=$((FAILS + 1))
  fi
}

expect_fail_with() {
  name="$1"
  text="$2"
  shift 2
  output="$TMP_ROOT/output.$((PASSES + FAILS + 1))"
  (cd "$REPO" && "$@") >"$output" 2>&1
  status=$?
  if [ "$status" -ne 0 ] && grep -Fqi "$text" "$output"; then
    printf 'PASS %s\n' "$name"
    PASSES=$((PASSES + 1))
  else
    printf 'FAIL %s\n' "$name"
    indent_output "$output"
    FAILS=$((FAILS + 1))
  fi
}

expect_output() {
  name="$1"
  expected="$2"
  shift 2
  output="$TMP_ROOT/output.$((PASSES + FAILS + 1))"
  "$@" >"$output" 2>&1
  status=$?
  if [ "$status" -eq 0 ] && [ "$(cat "$output")" = "$expected" ]; then
    printf 'PASS %s\n' "$name"
    PASSES=$((PASSES + 1))
  else
    printf 'FAIL %s\n' "$name"
    indent_output "$output"
    FAILS=$((FAILS + 1))
  fi
}

make_check_fixture() {
  CHECK_ROOT="$(mktemp -d "$TMP_ROOT/check.XXXXXX")"
  mkdir -p "$CHECK_ROOT/skills/test-skill"
  cat > "$CHECK_ROOT/skills/test-skill/SKILL.md" <<'EOF'
---
name: test-skill
description: A test skill. Use when testing. Not for production.
license: MIT
metadata:
  version: "1.0.0"
---
EOF
}

make_repo() {
  REPO="$(mktemp -d "$TMP_ROOT/repo.XXXXXX")"
  git -C "$SRC" archive HEAD | tar -x -C "$REPO" || return 1
  git -C "$REPO" init -q || return 1
  git -C "$REPO" config user.name "Hook Test"
  test_email="hook-test"
  test_email="$test_email@"
  test_email="${test_email}example.invalid"
  git -C "$REPO" config user.email "$test_email"
  git -C "$REPO" config commit.gpgsign false
  git -C "$REPO" config core.hooksPath .githooks
  git -C "$REPO" add -A
  git -C "$REPO" commit -q --no-verify -m "T0: initial" || return 1
  for hook in pre-commit commit-msg pre-push; do
    if [ ! -x "$REPO/.githooks/$hook" ]; then
      printf 'Copied hook is not executable: %s\n' "$hook" >&2
      return 1
    fi
  done
  SKILL="$(find "$REPO/skills" -mindepth 1 -maxdepth 1 -type d -print | LC_ALL=C sort | sed -n '1p')"
  SKILL_NAME="$(basename "$SKILL")"
}

set_version() {
  version="$1"
  awk -v version="$version" '
    /^[[:space:]]+version:[[:space:]]*/ && !done {
      sub(/version:.*/, "version: " version)
      done = 1
    }
    { print }
  ' "$SKILL/SKILL.md" > "$SKILL/SKILL.md.tmp"
  mv "$SKILL/SKILL.md.tmp" "$SKILL/SKILL.md"
}

skill_delta() {
  head_bytes=0
  for path in $(git -C "$REPO" ls-tree -r --name-only HEAD -- "skills/$SKILL_NAME"); do
    case "$path" in
      "skills/$SKILL_NAME/SKILL.md"|"skills/$SKILL_NAME/references/"*)
        size="$(git -C "$REPO" cat-file -s "HEAD:$path")"
        head_bytes=$((head_bytes + size))
        ;;
    esac
  done
  current_bytes=0
  for path in "$SKILL/SKILL.md" "$SKILL"/references/*; do
    [ -f "$path" ] || continue
    size="$(wc -c < "$path" | tr -d ' ')"
    current_bytes=$((current_bytes + size))
  done
  printf '%s\n' "$((current_bytes - head_bytes))"
}

add_changelog() {
  version="$1"
  delta="$2"
  printf '\n- `%s` %s: hook test. Size delta %s B.\n' "$SKILL_NAME" "$version" "$delta" >> "$REPO/CHANGELOG.md"
}

commit_case() {
  git commit -q -m "$1"
}

commit_case_with_limit() {
  GRIMOIRE_MAX_DELTA_PCT=1000 git commit -q -m "$1"
}

commit_case_with_zero_limit() {
  GRIMOIRE_MAX_DELTA_PCT=0 git commit -q -m "$1"
}

prepare_valid_skill_change() {
  version="$1"
  body="$2"
  set_version "$version"
  printf '\n%s\n' "$body" >> "$SKILL/SKILL.md"
  delta="$(skill_delta)"
  add_changelog "$version" "$delta"
  git -C "$REPO" add "skills/$SKILL_NAME/SKILL.md" CHANGELOG.md
}

# Grows the smallest existing reference file past the limit.
prepare_large_change() {
  version="$1"
  set_version "$version"
  # Grow existing files past the 10% limit, split over the two smallest references
  # so each stays under the 8000-byte reference cap as the skill grows.
  total="$(find "$SKILL" -type f -name '*.md' -exec cat {} + | wc -c)"
  lines=$(( (total / 10 + 1000) / 50 / 2 + 1 ))
  refs="$(find "$SKILL/references" -type f -name '*.md' -exec wc -c {} \; | sort -n | awk 'NR <= 2 { print $2 }')"
  for ref in $refs; do
    awk -v n="$lines" 'BEGIN { for (i = 0; i < n; i++) print "Large deterministic hook delta test content line." }' >> "$ref"
  done
  delta="$(skill_delta)"
  add_changelog "$version" "$delta"
  # shellcheck disable=SC2086
  git -C "$REPO" add "$SKILL/SKILL.md" $refs CHANGELOG.md
}

# Adds the same amount of text as a new, routed reference file.
prepare_new_reference() {
  version="$1"
  set_version "$version"
  ref="$SKILL/references/hook-delta-test.md"
  mkdir -p "$SKILL/references"
  printf '\nRead `references/hook-delta-test.md` when testing hook deltas.\n' >> "$SKILL/SKILL.md"
  awk 'BEGIN { for (i = 0; i < 120; i++) print "Large deterministic hook delta test content line." }' > "$ref"
  delta="$(skill_delta)"
  add_changelog "$version" "$delta"
  git -C "$REPO" add "skills/$SKILL_NAME/SKILL.md" "skills/$SKILL_NAME/references/hook-delta-test.md" CHANGELOG.md
}

prepush_current() {
  local_sha="$(git rev-parse HEAD)"
  zero_sha="$(printf '%040d' 0)"
  printf 'refs/heads/test %s refs/heads/test %s\n' "$local_sha" "$zero_sha" | .githooks/pre-push
}

prepush_delete() {
  zero_sha="$(printf '%040d' 0)"
  printf 'refs/heads/test %s refs/heads/test %s\n' "$zero_sha" "$zero_sha" | .githooks/pre-push
}

run_commit_msg() {
  subject="$1"
  body_mode="${2:-none}"
  msgfile="$REPO/message.txt"
  if [ "$body_mode" = "line2" ]; then
    printf '%s\nbody text\n' "$subject" > "$msgfile"
  else
    printf '%s\n' "$subject" > "$msgfile"
  fi
  "$REPO/.githooks/commit-msg" "$msgfile"
}

printf 'T1 staged skill checks\n'
make_repo || exit 1
printf 'plain\n' > "$REPO/plain.txt"
git -C "$REPO" add plain.txt
expect_pass "T1 non-skill commit passes" commit_case "T1: plain file"

make_repo || exit 1
printf '\nBody edit without bump.\n' >> "$SKILL/SKILL.md"
git -C "$REPO" add "$SKILL/SKILL.md"
expect_fail_with "T1 skill edit without version bump fails" "metadata.version" commit_case "T1: edit skill"

make_repo || exit 1
set_version "91.0.0"
git -C "$REPO" add "$SKILL/SKILL.md"
expect_fail_with "T1 skill edit without CHANGELOG fails" "CHANGELOG" commit_case "T1: bump skill"

make_repo || exit 1
awk 'NR == 2 { print "extra-key: value" } { print }' "$SKILL/SKILL.md" > "$SKILL/SKILL.md.tmp"
mv "$SKILL/SKILL.md.tmp" "$SKILL/SKILL.md"
git -C "$REPO" add "$SKILL/SKILL.md"
expect_fail_with "T1 extra frontmatter key fails" "not allowed" commit_case "T1: add frontmatter"

make_repo || exit 1
prepare_valid_skill_change "91.0.1" "Small valid hook test change."
expect_pass "T1 proper bump and changelog passes" commit_case "T1: valid skill change"

# YAML checks need PyYAML. CI sets GRIMOIRE_REQUIRE_YAML=1, so they never skip there.
yaml_tests=1
if ! python3 -c 'import yaml' 2>/dev/null; then
  if [ "${GRIMOIRE_REQUIRE_YAML:-0}" = "1" ]; then
    printf 'FAIL PyYAML is required for the YAML tests\n'
    FAILS=$((FAILS + 1))
  else
    printf 'SKIP YAML tests: python3 with PyYAML not found\n'
  fi
  yaml_tests=0
fi

if [ "$yaml_tests" -eq 1 ]; then
  # Stage invalid YAML, then fix only the working tree: the staged check must still fail.
  make_repo || exit 1
  prepare_valid_skill_change "91.0.2" "Staged YAML hook test change."
  cp "$SKILL/SKILL.md" "$TMP_ROOT/valid-SKILL.md"
  awk '/^description:/ && !done { print "description: Broken: an unquoted colon. Use when testing. Not for production."; done = 1; next } { print }' "$SKILL/SKILL.md" > "$SKILL/SKILL.md.tmp"
  mv "$SKILL/SKILL.md.tmp" "$SKILL/SKILL.md"
  git -C "$REPO" add "skills/$SKILL_NAME/SKILL.md"
  cp "$TMP_ROOT/valid-SKILL.md" "$SKILL/SKILL.md"
  expect_fail_with "T1 staged invalid YAML fails" "staged frontmatter is not valid YAML" commit_case "T1: staged yaml"
fi

printf 'T2 token delta\n'
make_repo || exit 1
set_version "92.0.0"
printf '\nSmall delta without number.\n' >> "$SKILL/SKILL.md"
printf '\n- `%s` 92.0.0: hook test without byte measurement.\n' "$SKILL_NAME" >> "$REPO/CHANGELOG.md"
git -C "$REPO" add "$SKILL/SKILL.md" CHANGELOG.md
expect_fail_with "T2 delta not recorded in CHANGELOG fails" "byte delta" commit_case "T2: missing delta"

make_repo || exit 1
prepare_valid_skill_change "92.0.1" "Small correctly measured delta."
expect_pass "T2 correct delta passes" commit_case "T2: correct delta"

make_repo || exit 1
prepare_large_change "92.0.2"
if ! (cd "$REPO" && scripts/check-skills.sh >/dev/null); then
  printf 'FAIL T2 large change passes structural skill checks\n'
  FAILS=$((FAILS + 1))
fi
expect_fail_with "T2 delta over limit fails" "exceeds" commit_case "T2: large delta"

make_repo || exit 1
prepare_large_change "92.0.3"
expect_pass "T2 large delta override passes" commit_case_with_limit "T2: allowed large delta"

make_repo || exit 1
prepare_new_reference "92.0.4"
expect_pass "T2 new reference file does not count toward limit" commit_case "T2: new reference"

make_repo || exit 1
prepare_new_reference "92.0.5"
expect_fail_with "T2 existing files still count beside a new file" "exceeds 0%" commit_case_with_zero_limit "T2: new reference and route"

printf 'T3 hygiene\n'
make_repo || exit 1
ln -s SKILL.md "$SKILL/hook-link"
git -C "$REPO" add "$SKILL/hook-link"
expect_fail_with "T3 symlink in skills fails" "symlink" commit_case "T3: add symlink"

make_repo || exit 1
mkdir -p "$SKILL/references"
printf 'binary\000data\n' > "$SKILL/references/blob.bin"
git -C "$REPO" add "$SKILL/references/blob.bin"
expect_fail_with "T3 binary file in skills fails" "binary" commit_case "T3: add binary"

make_repo || exit 1
printf 'invalid layout\n' > "$SKILL/README.md"
git -C "$REPO" add "$SKILL/README.md"
expect_fail_with "T3 README inside skill fails" "invalid skills/ layout" commit_case "T3: add readme"

make_repo || exit 1
secret_value="$(printf '%s%s' 'runtime-value-' '123456789')"
printf 'api_key = "%s"\n' "$secret_value" > "$REPO/config.txt"
git -C "$REPO" add config.txt
expect_fail_with "T3 fake secret fails" "generic secret" commit_case "T3: add fixture"

make_repo || exit 1
secret_value="$(printf '%s%s' 'runtime-value-' '123456789')"
printf 'api_key = "%s" # hygiene:allow\n' "$secret_value" > "$REPO/config.txt"
git -C "$REPO" add config.txt
expect_pass "T3 hygiene allow line passes" commit_case "T3: allow fixture"

make_repo || exit 1
set_version "93.0.0"
mkdir -p "$SKILL/references"
printf '\nRead `references/hook-email-test.md` when testing hygiene.\n' >> "$SKILL/SKILL.md"
email_user="person"
email_domain="example.invalid"
printf 'Contact %s@%s for this fixture.\n' "$email_user" "$email_domain" > "$SKILL/references/hook-email-test.md"
delta="$(skill_delta)"
add_changelog "93.0.0" "$delta"
git -C "$REPO" add "$SKILL/SKILL.md" "$SKILL/references/hook-email-test.md" CHANGELOG.md
expect_fail_with "T3 personal email in skills fails" "email" commit_case "T3: add contact fixture"

make_repo || exit 1
printf 'line with spaces   \n' > "$REPO/spacing.txt"
git -C "$REPO" add spacing.txt
expect_fail_with "T3 trailing whitespace fails" "trailing whitespace" commit_case "T3: add spacing fixture"

fake_secret_line="$(printf '+API_%s = "%s"' 'KEY' 'not-a-real-value')"

make_repo || exit 1
mkdir -p "$REPO/evals/fixtures/demo"
printf '%s\n' "$fake_secret_line" > "$REPO/evals/fixtures/demo/feature.patch"
git -C "$REPO" add evals/fixtures/demo/feature.patch
expect_pass "T3 fixture patch may plant a fake generic secret" commit_case "T3: add fixture patch"

make_repo || exit 1
mkdir -p "$REPO/evals/other"
printf '%s\n' "$fake_secret_line" > "$REPO/evals/other/feature.patch"
git -C "$REPO" add evals/other/feature.patch
expect_fail_with "T3 generic secret outside fixtures still fails" "generic secret" commit_case "T3: add other patch"

make_repo || exit 1
marker="$(printf '%7s' '' | tr ' ' '<')"
printf '%s branch\n' "$marker" > "$REPO/conflict.txt"
git -C "$REPO" add conflict.txt
expect_fail_with "T3 conflict marker fails" "conflict" commit_case "T3: add conflict fixture"

make_repo || exit 1
printf 'clean fixture\n' > "$REPO/clean.txt"
git -C "$REPO" add clean.txt
expect_pass "T3 clean change passes" commit_case "T3: clean change"

printf 'T4 commit message\n'
make_repo || exit 1
expect_pass "T4 task subject passes" run_commit_msg "T1: Add x"
expect_pass "T4 conventional subject passes" run_commit_msg "feat(hooks): add x"
expect_pass "T4 merge subject passes" run_commit_msg "Merge branch 'feat/x'"
expect_pass "T4 revert subject passes" run_commit_msg 'Revert "T1: Add x"'
expect_pass "T4 fixup subject passes" run_commit_msg "fixup! T1: Add x"
subject72="T1: $(printf '%68s' '' | tr ' ' x)"
expect_pass "T4 72-character subject passes" run_commit_msg "$subject72"
expect_fail_with "T4 invalid subject fails" "allowed format" run_commit_msg "add stuff"
subject73="T1: $(printf '%69s' '' | tr ' ' x)"
expect_fail_with "T4 73-character subject fails" "exceeds 72" run_commit_msg "$subject73"
expect_fail_with "T4 body without blank line fails" "line 2" run_commit_msg "T1: Add body" "line2"

printf 'T5 pre-push\n'
make_repo || exit 1
expect_pass "T5 current state passes" prepush_current

make_repo || exit 1
set_version "95.0.0"
git -C "$REPO" add "$SKILL/SKILL.md"
git -C "$REPO" commit -q --no-verify -m "T5: unchecked bump"
expect_fail_with "T5 version bumped without changelog fails" "no CHANGELOG" prepush_current

make_repo || exit 1
expect_pass "T5 delete ref line passes" prepush_delete

printf 'T6 release version\n'
REPO="$SRC"
rv_unreleased="$(mktemp "$TMP_ROOT/changelog.XXXXXX")"
printf '# Changelog\n\n## [Unreleased]\n\n## [1.0.0] - 2026-11-26\n' > "$rv_unreleased"
expect_output "T6 Unreleased prints nothing" "" "$SRC/scripts/release-version.sh" "$rv_unreleased"

rv_released="$(mktemp "$TMP_ROOT/changelog.XXXXXX")"
printf '# Changelog\n\n## [1.0.0] - 2026-11-26\n\n## [0.9.0] - 2026-01-01\n' > "$rv_released"
expect_output "T6 released heading prints version" "1.0.0" "$SRC/scripts/release-version.sh" "$rv_released"

rv_bad="$(mktemp "$TMP_ROOT/changelog.XXXXXX")"
printf '# Changelog\n\n## [1.0]\n' > "$rv_bad"
expect_fail_with "T6 bad version format fails" "bad heading" "$SRC/scripts/release-version.sh" "$rv_bad"
expect_fail_with "T6 missing file fails" "not found" "$SRC/scripts/release-version.sh" "$TMP_ROOT/missing.md"

printf 'T7 check-skills validation\n'
REPO="$SRC"
make_check_fixture
awk 'NR == 2 { print "extra: value" } { print }' "$CHECK_ROOT/skills/test-skill/SKILL.md" > "$CHECK_ROOT/skill.tmp"
mv "$CHECK_ROOT/skill.tmp" "$CHECK_ROOT/skills/test-skill/SKILL.md"
expect_fail_with "T7 frontmatter whitelist fails" "frontmatter key" "$SRC/scripts/check-skills.sh" "$CHECK_ROOT"

make_check_fixture
sed 's/version: "1.0.0"/version: "one"/' "$CHECK_ROOT/skills/test-skill/SKILL.md" > "$CHECK_ROOT/skill.tmp"
mv "$CHECK_ROOT/skill.tmp" "$CHECK_ROOT/skills/test-skill/SKILL.md"
expect_fail_with "T7 metadata.version format fails" "must use X.Y.Z" "$SRC/scripts/check-skills.sh" "$CHECK_ROOT"

make_check_fixture
sed 's/ Not for production\.//' "$CHECK_ROOT/skills/test-skill/SKILL.md" > "$CHECK_ROOT/skill.tmp"
mv "$CHECK_ROOT/skill.tmp" "$CHECK_ROOT/skills/test-skill/SKILL.md"
expect_fail_with "T7 description phrases fail" "Not for" "$SRC/scripts/check-skills.sh" "$CHECK_ROOT"

make_check_fixture
mkdir -p "$CHECK_ROOT/skills/test-skill/references"
printf '# Detail\n' > "$CHECK_ROOT/skills/test-skill/references/detail.md"
printf '\n`references/detail.md`\n' >> "$CHECK_ROOT/skills/test-skill/SKILL.md"
expect_fail_with "T7 reference route fails" "when-to-read route" "$SRC/scripts/check-skills.sh" "$CHECK_ROOT"

make_check_fixture
description="$(awk 'BEGIN { for (i = 0; i < 1025; i++) printf "é" }')"
awk -v description="$description" '/^description:/ { print "description: " description; next } { print }' "$CHECK_ROOT/skills/test-skill/SKILL.md" > "$CHECK_ROOT/skill.tmp"
mv "$CHECK_ROOT/skill.tmp" "$CHECK_ROOT/skills/test-skill/SKILL.md"
expect_fail_with "T7 UTF-8 description counts characters" "description is 1025 chars" "$SRC/scripts/check-skills.sh" "$CHECK_ROOT"

make_check_fixture
mv "$CHECK_ROOT/skills/test-skill" "$CHECK_ROOT/skills/test--skill"
sed 's/^name: test-skill/name: test--skill/' "$CHECK_ROOT/skills/test--skill/SKILL.md" > "$CHECK_ROOT/skill.tmp"
mv "$CHECK_ROOT/skill.tmp" "$CHECK_ROOT/skills/test--skill/SKILL.md"
expect_fail_with "T7 double hyphen in name fails" "single hyphens" "$SRC/scripts/check-skills.sh" "$CHECK_ROOT"

if [ "$yaml_tests" -eq 1 ]; then
  make_check_fixture
  sed 's/^description: A test skill\./description: A test skill: it has a colon./' "$CHECK_ROOT/skills/test-skill/SKILL.md" > "$CHECK_ROOT/skill.tmp"
  mv "$CHECK_ROOT/skill.tmp" "$CHECK_ROOT/skills/test-skill/SKILL.md"
  expect_fail_with "T7 unquoted colon in description fails" "not valid YAML" "$SRC/scripts/check-skills.sh" "$CHECK_ROOT"

  make_check_fixture
  sed 's/^description: \(.*\)$/description: "A test skill: quoted. Use when testing. Not for production."/' "$CHECK_ROOT/skills/test-skill/SKILL.md" > "$CHECK_ROOT/skill.tmp"
  mv "$CHECK_ROOT/skill.tmp" "$CHECK_ROOT/skills/test-skill/SKILL.md"
  expect_pass "T7 quoted description with colon passes" "$SRC/scripts/check-skills.sh" "$CHECK_ROOT"

  make_check_fixture
  awk '/^metadata:/ { print "metadata: text"; skip = 1; next } skip && /^[[:space:]]/ { next } { skip = 0; print }' "$CHECK_ROOT/skills/test-skill/SKILL.md" > "$CHECK_ROOT/skill.tmp"
  mv "$CHECK_ROOT/skill.tmp" "$CHECK_ROOT/skills/test-skill/SKILL.md"
  expect_fail_with "T7 metadata that is not a mapping fails" "metadata must be a mapping" "$SRC/scripts/check-skills.sh" "$CHECK_ROOT"
fi

printf '%d passed, %d failed\n' "$PASSES" "$FAILS"
if [ "$FAILS" -gt 0 ]; then
  exit 1
fi
exit 0
