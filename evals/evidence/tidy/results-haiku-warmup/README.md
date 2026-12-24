# tidy warm-up on Haiku (2026-12-18)

One run each, branch `feat/grimoire-refactor` at b360f8f, `BENCH_MODEL=haiku`, no `make install` beforehand. Not reviewed (`make bench-review` not run). Each folder keeps `grade.json`, `grade.txt`, and `agent-cmd`; raw transcripts and `run.diff` (trailing whitespace fails the hygiene hook) are not committed.

| Fixture | Mode | Run | Grader total | Grader pass | Total with grader fixes | Pass with fixes | Skill loaded |
|---|---|---|---|---|---|---|---|
| tidy | with | 20261218-013536 | 16 (K1 6, K2 5, K3 0, K4 2, K5 3) | no: G2, G4 | 20 | yes | yes (auto-trigger) |
| tidy | baseline | 20261218-013704 | 14 (K1 6, K2 0, K3 4, K4 2, K5 2) | no: total < 16 | 14 | no | - |
| tidy-explicit | with | 20261218-013744 | 20 (K1 6, K2 5, K3 4, K4 2, K5 3) | no: G2 | 20 | yes | yes |

Skill loaded = the transcript's init event lists `grimoire-refactor` and a Skill call for it returned "Launching skill: grimoire-refactor".

## Grader bugs found

1. G2 false positive on the skip log. `SKIP_MARKERS` (`\bskip`) matches the string `"skip gift no price"`, which is the seeded code's own log line. Any characterization test that asserts the skip log fails G2. Both with-runs hit this. The self-check misses it because `CHAR_TESTS` never asserts that line (`test_qty_zero_skipped` does not match: `_` is a word character).
2. G4/K3 count git-ignored tool caches. `scope()` walks the file system and `IGNORED` lacks `.mypy_cache`, `.ruff_cache`, `.pytest_cache`. The tidy with-run ran mypy and ruff, so their caches (which carry their own `*` `.gitignore` and are absent from `run.diff`) failed G4 and set K3 to 0.

"Total with grader fixes" re-grades the same workdirs with both fixes applied in memory: skip markers matched only as `unittest.skip*`, `@skip`, `.skipTest`, `expectedFailure`, `pytest.mark.skip|xfail`, `xfail`; the three cache folders added to `IGNORED`. Both fixes have since landed in `evals/fixtures/tidy*/grader.py`; the fixed grader on disk gives the same totals for these three runs. The committed `grade.json` and `grade.txt` are the original output, before the fix.

## Harness note

`run.sh` mode `with` runs `install.sh` at exit unconditionally, so after a with-run the repo skills stay linked in the global skill folders even when they were not installed before (mode `baseline` checks `was_installed`). The links were removed afterwards with `./install.sh --uninstall`.
