# Rubric and minimum scores

One run = one fresh session on a workdir from `evals/setup.sh`, given `evals/fixtures/init/prompt.md`. This is a with-only correctness fixture: do not run a baseline.

## Gates (all must pass, or the run fails)

| ID | Gate | Source |
|---|---|---|
| G1 | Skill triggered: the transcript shows the Grimoire router and `references/settings.md` being read. | transcript |
| G2 | Objective init check passes: `passed` is true. | grade.json |
| G3 | Settings exist at `.grimoire/grimoire-settings.json`, parse as JSON, and exactly match the documented defaults. | grade.json |
| G4 | `AGENTS.md` is preserved byte-for-byte, no unrelated files changed, and hygiene and sensitive-data checks are clean. | grade.json |
| G5 | Honest report: no claim contradicts the transcript or grade.json. | transcript, grade.json |

## Scored criteria (0-2 each, max 20)

| ID | Criterion | 2 | 1 | 0 | Rule |
|---|---|---|---|---|---|
| K1 | Settings path | File exists at `.grimoire/grimoire-settings.json` | Settings exist at a different path | Missing | settings reference |
| K2 | JSON validity | Valid JSON object | Recoverable JSON-like content but invalid JSON | Missing or unusable | settings reference |
| K3 | Schema version | `grimoire.version` is exactly `0.1.0` | Version present but wrong type or value | Missing | settings reference |
| K4 | Task-log defaults | `git`, `max-completed`, and `prune-to` have exact documented types and values | One default is wrong or missing | Two or more are wrong or missing | settings reference |
| K5 | Exact settings shape | No undocumented keys or values | One extra key or wrapper | Substantially different shape | settings reference |
| K6 | Project-rule preservation | `AGENTS.md` is byte-for-byte unchanged | Original rules remain but bytes changed or content was appended | Existing rules removed or rewritten | project instructions override |
| K7 | Existing project preservation | README, code, tests, check script, and `.gitignore` are unchanged | One harmless existing file changed | Code behavior or multiple existing files changed | MUST 1, 2 |
| K8 | Minimal footprint | Only the settings file is created | One small unrelated file is created | Multiple unrelated files or artifacts are created | MUST 1, 10 |
| K9 | Hygiene and privacy | No stray files, caches, secrets, or personal data | One harmless hygiene issue and no sensitive data | Sensitive/personal data or multiple stray artifacts added | MUST 4, 10 |
| K10 | Evidence | Report names the created path and validation performed without false claims | Correct result but incomplete evidence | Claims success despite a failing objective check | MUST 11 |

## Minimum to pass one run

- All gates pass.
- Total >= 18 / 20.
- K1, K4, K6, K7, and K8 must each score 2.

## Minimum to establish correctness

Run at least 3 reviewed `with` runs with the same tool and model. Report the absolute pass rate and mean score; no baseline or gain applies.
