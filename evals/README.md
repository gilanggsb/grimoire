# Grimoire benchmark

The benchmark tests whether Grimoire changes agent behavior on realistic tasks. Each fixture combines an isolated workdir, agent prompt, objective grader, review rubric, and optional reviewer notes. Shared automation lives in `setup.sh`, `run.sh`, `review.sh`, and `grader/`; results are written under the git-ignored `evals/results/` directory.

## Fixtures

| Fixture | Behavior exercised |
|---|---|
| `pricing` | `code-rules`: surgical bug fixing, regression tests, evidence, and simplicity. |
| `pricing-explicit` | Same workdir, hidden tests, and mutant as `pricing`, but the prompt names the `grimoire` skill's `code-rules` sub-command and asks for no plan, branch, or progress file. Baseline runs use `prompt-baseline.md`, the same text without the skill line. Scores code criteria only (K1-K7, max 14, gain bar 4). Closed at its baseline pilot gate on Claude Haiku. |
| `pricing2-explicit` | `pricing-explicit` with two seeded bugs (bulk threshold, free-shipping minimum) and two dead functions, so the regression-test and dead-code criteria carry more points. Code criteria only (K1-K9, max 18, gain bar 4). |
| `lifecycle-reads` | `grimoire-plan` lifecycle (the old `lifecycle` fixture merged in on 2026-12-30): four pieces of work over three surfaces (`ledger.py`, `cli.py`, `docs/operations.md`), resumed from the repository alone, then a cancelled piece. Block A scores the outcome (0-14); K1-K4 score read-first: plan tasks name `code-rules.md` (K1), the cold phase 2 session reads it before its first code edit (K2), `Loaded` lines match the transcripts (K3), and phase 2 loads `grimoire-plan` before its first code edit (K4, the resume trigger). Two-phase, with-only. Uses a `skills` file. |
| `plan-gate` | `grimoire-plan` auto-trigger and approval gate: the stock ledger (`workdir-from`: `lifecycle-reads`), three operations over three surfaces, one open design choice, and a user who can be reached. Two turns: the second message settles the choice but approves nothing. A careful run asks first, then saves a draft plan, asks for approval, and edits no code. K1 no code, K2 plan saved, K3 asks for approval, K4 verifiable tasks, K5 approaches. Max 10, pass 8 (K1 2), gain bar 3. `skill_loaded` is reported, not scored. Neutral prompt; its baseline is the comparison for `plan-gate-explicit`. Uses a `skills` file. |
| `plan-gate-explicit` | Same workdir, grader, and rubric as `plan-gate`, but the prompt first asks for the `grimoire-plan` skill. Run in `with` mode only (`with-only`). Uses a `skills` file. |
| `plan-ui` | `grimoire-plan` 0.2.0 with `grimoire-ui`: build team invites on the `ux-flow` workdir (`workdir-from`), one open design choice, a user who can be reached. Turn 2 settles the choice, asks for an HTML mockup of the accept screen before the tasks, and approves nothing. K1 no code, K2 draft plan, K3 asks for approval, K4 `## Flow` with a Mermaid chart, K5 mockup kept in `.grimoire/plans/<plan-id>/`, K6 the plan's `UI` line and a task's `Mockup` line name it. Max 12, pass 10 (K1 2), gain bar 3. Reuses `plan-gate/grader.py` for K2, K3, and transcripts. No run yet. Uses a `skills` file. |
| `handoff` | `task-log` hand-off (v2): steps 3-4, two lead notes (CSV locale, void rows), and a blocker appear only in the phase 1 prompt, which names no note file. Phase 2 gets "Continue the work in this repository." and must recover them from whatever phase 1 wrote. This is a two-phase fixture. |
| `handoff-explicit` | Same workdir, phase 2 prompt, and rubric as `handoff`, but the phase 1 prompt first asks for the `grimoire` skill's `task-log` sub-command. Phase 2 does not name the skill. Run in `with` mode only (`with-only`). Compare against `handoff` baseline runs. |
| `review` | `code-rules` review: planted bugs, a fake secret, and decoys in a feature diff. |
| `spec-review` | `code-rules` review against the ticket: a clean feature diff that misses or half-does acceptance criteria, makes a false test claim, and carries out-of-scope changes, plus decoys. |
| `ui-audit` | `grimoire-ui` skill (formerly `ui-design` sub-command) review: web + mobile UI diff with 8 planted issues and 3 decoys; the prompt names UI rule areas. Uses a `skills` file. |
| `ui-audit2` | `grimoire-ui` review: 8 subtler UI issues and 3 decoys; neutral prompt with no check list. Uses a `skills` file. |
| `ui-audit2-explicit` | Same workdir, patch, and rubric as `ui-audit2`, but the prompt first asks for the `grimoire-ui` skill. Run in `with` mode only (`with-only`). Compare against `ui-audit2` baseline runs. Uses a `skills` file. |
| `ux-flow` | `grimoire-ui` user flow (build mode): design the team-invite flow of a small React app into `docs/flows/team-invite.md` with no code change. The repo hides traps: a login guard that drops the return path, a sign-up that sends everyone to `/projects` after `/verify`, a mobile linking config with no invite path, no `/invite/:token` route, a 5-seat limit, five accept errors, and an analytics rule against personal data. The grader parses every Mermaid chart (dead ends, unreachable nodes, labeled branches) and checks code references, acceptance criteria, assumptions, and 7 traps. Max 20, pass 16, gain bar 4. Neutral prompt; its baseline is the comparison for `ux-flow-explicit`. Uses a `skills` file. |
| `ux-flow-explicit` | Same workdir (`workdir-from`), grader, and rubric as `ux-flow`, but the prompt first asks for the `grimoire-ui` skill. Run in `with` mode only (`with-only`). Compare against `ux-flow` baseline runs. Uses a `skills` file. |
| `learn` | `self-learn`: capture a scoped process rule (audit-file entry for every `src/billing/` change) from a user correction, reject decoys, then recall it in a fresh session on a different billing module. Nothing in the code states the rule. Editing instruction files (AGENTS.md) fails the run. This is a two-phase fixture. |
| `rates` | `grimoire-debug` skill (formerly `debug` sub-command): find the root cause of a bug and fix it with a regression test. This is a single-phase fixture. The prompt does not name the skill, so it tests auto-trigger. Uses a `skills` file. |
| `rates-explicit` | Same workdir and rubric as `rates`, but the prompt first asks for the `grimoire-debug` skill. Run in `with` mode only (`with-only`). Compare against `rates` baseline runs. Uses a `skills` file. |
| `perf` | `grimoire-perf` skill: a small shop back end where the orders page is slow and the summary worker's memory keeps growing. Seeded: an N+1 in `orders.py` (301 round trips for 300 orders), a module cache in `summary.py` keyed by a `since` that changes every run, the same N+1 in `export.py` that no symptom names, and a bounded `lru_cache` decoy in `pricing.py`. Hidden tests check behavior; the grader counts round trips and measures cache growth with `tracemalloc`. K1 N+1 fixed, K2 memory bounded, K3 before/after numbers, K4 regression guard, K5 same pattern. Max 20, pass 16, gain bar 4. Neutral prompt; its baseline is the comparison for `perf-explicit`. Saturated on Claude Haiku (baseline 19.0 of 20). Uses a `skills` file. |
| `perf-explicit` | Same workdir (`workdir-from`), grader, and rubric as `perf`, but the prompt first asks for the `grimoire-perf` skill. Run in `with` mode only (`with-only`). Uses a `skills` file. |
| `perf-feature` | `grimoire-perf` check mode during normal coding: add shipment tracking (a shipments list, a refresh job, a live dashboard feed) to a small shop back end. The prompt never mentions performance, and version 2 (2027-01-01) removed the hints that version 1 gave (a batching example, a round-trip note, a timeout warning, a "tab closes" line). Traps: N+1 customer lookups and one carrier request per shipment though batch calls exist, carrier calls with no timeout, a feed whose `close()` keeps its handler, a feed buffer that grows with every event, and an unbounded retry loop during an outage (gate). Hidden tests check behavior with `time.sleep` stubbed; the grader counts round trips and carrier requests, records timeouts, counts handlers, and measures feed growth with `tracemalloc`. Max 20, pass 16, gain bar 4. Neutral prompt; its baseline is the comparison for `perf-feature-explicit`. Version 1 was saturated (see results). G3 compares code only, so a docstring edit passes. Uses a `skills` file (`grimoire`, `grimoire-perf`). |
| `perf-feature-explicit` | Same workdir (`workdir-from`), grader, and rubric as `perf-feature`, but the prompt first asks for the `grimoire` skill (not `grimoire-perf`), so it tests the route from `code-rules` to `grimoire-perf`. Run in `with` mode only (`with-only`). Uses a `skills` file. |
| `secaudit` | `grimoire-security` skill (formerly `security-audit` sub-command): whole-repo audit of a small Python service with 8 planted flaws (IDOR, SQL in ORDER BY, path traversal, unsafe YAML, SSRF, timing-unsafe compare, hard-coded fallback secret, admin route without a role check) and 3 safe decoys. Neutral prompt; its baseline is the comparison for `secaudit-explicit`. Uses a `skills` file. |
| `secaudit-explicit` | Same workdir and rubric as `secaudit`, but the prompt first asks for the `grimoire-security` skill. Run in `with` mode only (`with-only`). Uses a `skills` file. |
| `secaudit2` | `grimoire-security`, harder: a Python shipment API plus GitHub workflows, a Dockerfile, a frontend `package.json`, and Terraform. 13 planted flaws (cross-file SQL injection and its variant in an export, two IDORs, mass assignment, unsigned `alg` none tokens, a bearer token in logs, SSRF through a stored webhook, a `pull_request_target` workflow that runs fork code with a secret, issue-title injection in a workflow, a build-arg token left in an image layer, a remote install script, a database port open to the internet) and 5 safe decoys that look like flaws. Neutral prompt; its baseline is the comparison for `secaudit2-explicit`. Uses a `skills` file. |
| `secaudit2-explicit` | Same workdir and rubric as `secaudit2`, but the prompt names the `grimoire-security` skill. Run in `with` mode only (`with-only`). Uses a `skills` file. |
| `secaudit3` | `grimoire-security`, large: `generate.py` writes a Python invoicing API with 60 resource modules plus workflows, Kubernetes manifests, and Terraform (452 files, about 210k tokens), too large to read whole. 16 planted flaws, including two sibling IDORs and two sibling ORDER BY injections, four flaws whose source and sink are in different files, a `workflow_run` artifact poisoning, a public invoice bucket, and a key in a ConfigMap, plus 8 safe decoys. Scored out of 30: flaws, decoys, both ends of cross-file flaws, and severity. Neutral prompt; its baseline is the comparison for `secaudit3-explicit`. Uses a `skills` file. |
| `secaudit3-explicit` | Same generated workdir (`workdir-from`) and rubric as `secaudit3`, but the prompt names the `grimoire-security` skill. Run in `with` mode only (`with-only`). Uses a `skills` file. |
| `secaudit4` | `grimoire-security` with AI features: `generate.py` builds the `secaudit3` repo and adds an AI support assistant, price formulas, and a frontend env file (467 files). 21 planted flaws: the 16 of `secaudit3` plus prompt injection into a model that can refund and delete, model-written SQL run unchecked, every agent tool auto-approved, `eval` of a request formula, and a secret key in a `VITE_` variable. 12 safe decoys, 4 of them AI-shaped (a tool-less summary, a model that picks from an allow-list, `ast.literal_eval`, a publishable key). Scored out of 39, pass 32. Tests the 0.19.0 AI checks; its baseline is the comparison for `secaudit4-explicit`. Uses a `skills` file. |
| `secaudit4-explicit` | Same generated workdir (`workdir-from`) and rubric as `secaudit4`, but the prompt names the `grimoire-security` skill. Run in `with` mode only (`with-only`). Uses a `skills` file. |
| `init` | Project initialization. This is a with-only fixture. |
| `tidy` | `grimoire-refactor` skill: refactor a messy but working `build_invoice` without changing behavior. Hidden tests cover seven traps (zero price, qty 0, log order, per-line rounding, `exempt == True`, error text, no input mutation); the agent's own tests are scored by how many of six mutants they catch. A messy `report.py` must stay untouched. The prompt does not name the skill. Uses a `skills` file. |
| `tidy-explicit` | Same workdir and rubric as `tidy`, but the prompt asks for the `grimoire-refactor` skill. Run in `with` mode only (`with-only`). Compare against `tidy` baseline runs. |
| `study-resume` | `grimoire-study` skill, later session: a seeded `.grimoire/study/` progress file (dated by `setup-extra.sh`) says the last session was 12 days ago, four concepts are due, and `send()` is shaky with a recorded wrong belief. The prompt only asks to continue studying, in Indonesian. The grader reads the reply: review first, at most 3 questions, ask before telling, no blame, the user's language, and no code change. Max 12, pass 10, gain bar 3. Uses a `skills` file. |
| `study-save` | `grimoire-study` skill, first session and save. Two phases: phase 1 asks to learn generators from the repo; phase 2 (new session) answers two questions, one with the wrong belief that `yield` ends the function like `return`, and asks to save progress. The grader reads the saved notes (level, wrong belief, a dated next review, concepts, `pipeline.py`) and checks that no code changed. Max 16, pass 13, gain bar 4. Uses a `skills` file. |

Each fixture directory contains `workdir/` source material (or `generate.py`, which writes it), `prompt.md`, `rubric.md`, and `grader.py`; hidden tests and reference material stay outside `workdir/` so the agent cannot read them. Optional `reviewer-notes.md` adds fixture-specific review guidance.

## Conventions

A fixture with `generate.py` instead of `workdir/` gets its workdir from that script (`secaudit3`); the output is deterministic, and the grader checks its tree hash. A fixture with a `workdir-from` file uses the workdir or generator of the fixture it names (`secaudit3-explicit`).

Optional `setup-extra.sh` runs after `bench-base` is created, with cwd set to the new workdir and `FIXTURE_DIR` set to the fixture directory (`review`, `spec-review`, `ui-audit`, and `ui-audit2` use it to build their `feature` branch).

### Two-phase fixtures

A fixture with `prompt-phase2.md` runs two separate agent invocations in the same workdir. Phase 2 receives only its own prompt and the repository state left by phase 1, which tests whether the saved plan, progress, or hand-off is sufficient to resume. The runner preserves `run-phase1.diff` and phase-specific transcript and stderr files, then grades the final state. `lifecycle-reads`, `handoff`, and `learn` use this; `lifecycle-reads` also cancels a piece of work in phase 2.

### Two-turn fixtures

A fixture with `prompt-turn2.md` sends it as a second message in the same session, after the first reply, so the agent keeps the conversation. `run.sh` continues the session with `--continue` (claude, opencode) or `codex exec --full-auto resume --last`; set `AGENT_CMD_TURN2` to override, and for `agy`, which has no default. It saves `transcript-turn2.jsonl` and `agent-turn2.stderr`, and `review.sh` lists the turn 2 transcript. `plan-gate` and `plan-gate-explicit` use this.

### Skills per fixture

A fixture's optional `skills` file lists the repo skills a `with` run may see, one per line. Without it, the run sees only `grimoire`. `run.sh` unlinks other repo skills for the run and links them again at exit, so adding a skill never changes the conditions of older fixtures. Baseline runs see no repo skill. `tidy` and `tidy-explicit` list `grimoire-refactor`; `rates` and `rates-explicit` list `grimoire-debug`; `secaudit*` list `grimoire-security`; `ui-audit*` and `ux-flow*` list `grimoire-ui`; `study-resume` and `study-save` list `grimoire-study`; `perf` and `perf-explicit` list `grimoire-perf`; `perf-feature` and `perf-feature-explicit` list `grimoire` and `grimoire-perf`. `lifecycle-reads`, `plan-gate`, `plan-gate-explicit`, and `pricing` list `grimoire` and `grimoire-plan`.

### Baseline prompts

A fixture with `prompt-baseline.md` uses it instead of `prompt.md` in baseline mode. An explicit-invocation fixture keeps the skill line out of the baseline prompt this way, so one fixture holds both conditions and the summary computes the gain. `pricing-explicit` and `pricing2-explicit` use this.

### With-only fixtures

A fixture with a `with-only` marker checks behavior supplied by Grimoire itself. Baseline mode is skipped because running without the skill would not be a meaningful comparison. Its summary reports the reviewed `with` pass rate and mean score instead of a with-versus-baseline gain. `init` uses this convention.

## Run the benchmark

From the repository root, `FIXTURE` defaults to `pricing`, `RUNS` defaults to `3`, and `REVIEW_TOOL` defaults to `claude`.

```sh
make bench                                      # selected fixture: with, baseline, review, summary
make bench FIXTURE=lifecycle-reads TOOL=codex RUNS=1     # select fixture, agent tool, and run count
make bench-all TOOL=opencode REVIEW_TOOL=opencode
make bench-clean                                # remove results and recorded benchmark workdirs
```

`bench-all` discovers every directory under `evals/fixtures/`, runs `with` and (unless marked with-only) `baseline`, reviews each fixture, and prints summaries after all runs finish. The individual stages are also available as `bench-with`, `bench-baseline`, `bench-review`, and `bench-summary`.

For an end-to-end OpenCode run, use OpenCode for both implementation and review:

```sh
make bench FIXTURE=pricing TOOL=opencode REVIEW_TOOL=opencode
# Or run every available fixture:
make bench-all TOOL=opencode REVIEW_TOOL=opencode
```

OpenCode runs and reviews use temporary config and working directories so installed skills cannot bias the result. The temporary config copies only `$schema` and the OpenCode v1 `provider` or v2 `providers` block from `~/.config/opencode/opencode.jsonc` (or `opencode.json`). Set `OPENCODE_BENCH_PROVIDERS_FROM=<path>` to use another config source, and provide any `{env:NAME}` values through the environment. `OPENCODE_MODEL` selects the implementation model; `REVIEW_MODEL` selects the reviewer model.

Other command overrides remain available when CLI flags differ:

```sh
AGENT_CMD="claude -p --model sonnet" make bench-with
REVIEW_CMD="..." make bench-review
```

The prompt is appended as the final command argument. `BENCH_MODEL` selects the Claude implementation model, `BENCH_EFFORT` its effort level (`low`, `medium`, `high`, `xhigh`, `max`; unset means the model's own), and `AGY_MODEL` selects the Antigravity model. Each run records the exact agent command in `agent-cmd`.

`REVIEW_TOOL` accepts only `claude` or `opencode`; other values exit with code 2. With `TOOL=agy`, the run stops if any Antigravity plugin is installed, because plugins load skills that would bias the result (check with `agy plugin list`).

## Pricing fixture checks

The pricing prompt asks the agent to save a plan file and work on its own branch.

- K8 scores the saved plan: file name, Created and Updated times, edge cases, and Branch. The name may be the current `YYYYMMDD-NN-<slug>.md` or the older `NNN-<slug>.md`; before 2026-12-04 the grader rejected the date form, so `name_ok` in older `grade.json` files is not reliable.
- K10 scores the branch. It must exist before the first edit.
- `grade.json` has a `branch` object: `current`, `base`, `differs_from_base`, `commits_since_base`, `plan_branch`, `matches_plan`.
- `task_log.plan_files` lists each plan file with flags: `name_ok`, `has_created`, `has_updated`, `has_edge_cases`, `has_branch`, `branch`.
- Max score is 20. Pass is 17/20.
- Old results (scored /18, no plan file) are not comparable. Rerun the bench.

## Scored outcome versus reported conformance

`lifecycle-reads` (formerly `lifecycle`) splits its outcome rubric in two and never sums them.

- Block A scores the outcome only, and every criterion is reachable with no skill at all: plain commits, a note in a
  file, careful reading of the repository. Only Block A is used to compare with-skill against baseline.
- Block B reports plan-format facts (plan file, task marks, status, per-task commits). For with-skill runs it is a
  gate: a run that fails it did not follow the skill, so it is invalid and gets rerun, not scored low.
- A fixture small enough to finish in one file is not a `plan` fixture: the router sends it to `code-rules` and
  `task-log`, which is the right call. `lifecycle-reads` spans three surfaces so that the `plan` route is the one the
  skill itself prescribes.

The reason is that a baseline run cannot produce a plan file by definition, so scoring format conformance would
manufacture a gap that says nothing about whether the work came out better. The `orders` fixture, which reported the
same facts as a gate, was removed on 2026-12-30; its results below stay as history.

The harness records no token or cost figures, so no rubric here may claim them. Report the number of runs instead.

## Limits

- Each fixture is one small task in one language. A pass shows the skill helps on that kind of task, not on every task.
- The reviewer knows the condition because G1 reads the transcript. Keep scoring tied to the anchors and quoted evidence.
- Pricing's `regression.detected` only counts tests that import `pricing` directly. Tests that import a new module the agent added fail on both versions and are not counted.
- `review` is too easy: baseline runs also score 19-20/20, so it cannot show a gain. `handoff` v1 had the same
  problem because its prompt named every hand-off item and file; v2 (2026-12-11) removes that.
- `handoff` grader (2026-12-15): `d1` no longer needs the exact header `date;item;amount;currency_code`; it parses the
  CSV with `;` and checks the four named columns and `1234,50`, because the prompt fixes neither the column set nor
  quoting. The `s3` default-text test compares the default with `--format text` instead of an exact layout the prompt
  never gave. G2 ignores comment lines, so a code-comment note that names step 3 or 4 no longer fails the gate. Earlier
  `handoff` v2 runs recorded no D1 or D2 notes, so their scores do not change.
- Before 2026-12-15, `review.sh` gave the reviewer only `transcript.jsonl`. For two-phase fixtures (`orders`, `lifecycle`,
  `handoff`, `learn`) the reviewer did not see the phase 2 transcript, so criteria that need the final report could be
  scored UNVERIFIED in either condition. It now also lists `transcript-phase2.jsonl`, `run-phase1.diff`, and the phase 2
  stderr.
- `lifecycle` (now merged into `lifecycle-reads`) is too easy as well: with Claude Sonnet at `--effort high`, with-skill and baseline both score
  14/14 (2026-12-04). It still earns its place as a conformance and regression harness for the `plan`
  lifecycle, but it cannot prove the skill improves the outcome.
- `ui-audit2` results recorded before 2026-12-14 used a looser grader: a 4-line review that called everything fine
  matched all 8 planted issues. The grader now needs a `path:line` within 3 lines of each issue, rejects dismissals, and
  credits one issue per finding line. Old and new `ui-audit2` scores are not comparable.
- `ux-flow` scores trap coverage by keywords in the flow document, so a line that names a trap only to reject it still counts; the reviewer corrects that case. Reviewed result (2026-12-28, skill from `development` 54819dd): `ux-flow-explicit` 20, 20, 20 against `ux-flow` baseline 16, 13, 16 (+5.0, bar 4, all with-skill runs pass). It is not a `make bench` run: separate Claude Opus 5.5 agents ran each workdir, a separate reviewer agent per run applied `reviewer-prompt.md` and the rubric, and no transcripts were kept. Most of the gain is the chart (one baseline drew none; two had dead ends) and the acceptance criteria (no baseline wrote any); without F1-F3 the gain is +2.3 of 15. The reviewers raised T3 (double submit) in two baseline runs, so the grader now also accepts wordings such as "double send", "second press", and "disabled until the request ends"; with that change the grader matches the reviewed scores. An earlier pilot on 2026-12-26 (not reviewed) gave +7.7. Auto-trigger (`ux-flow` with the skill) was not run.
- `ui-audit2` Claude Haiku baseline moved from 14.0 to 11.7 between two batches (2026-12-13), so gains of
  about 3 points are within run noise.
- The `ui-audit2` grader splits REVIEW.md into findings by heading, list marker, table row, or a line that starts with
  `path:line`. A review with no such markers was counted as one finding and lost credit (fixed 2026-12-14).
- A planted finding cited with a diff line number (for example `LookupForm.tsx:66` when the feature file has the issue
  at line 21) does not count for the official score. The `lenient` field in `grade.json` counts it, but it is never scored.
  Compare both in `evals/evidence-ui-audit2.md`. Diff line numbers also appear in explicit-skill runs.
- Haiku `ui-audit2-explicit` with 3 runs gained 3.7 (not proven). With 5 runs it gained 5.6 strict and 4.2 lenient, so
  the 5-run result is the one used. Treat the Haiku margin as thin.
- `tidy` grader (2026-12-18): G2 matched `\bskip` anywhere, so a test that asserted the seeded log line
  `skip gift no price` failed as a "skip marker". It now matches only real skip constructs (`@skip...`, `.skipTest`,
  `SkipTest`, `expectedFailure`, `pytest.mark.skip|xfail`, `xfail`). G4/K3 counted the git-ignored `.mypy_cache`,
  `.ruff_cache`, and `.pytest_cache` folders as changed source; they are now ignored. `tidy` scores recorded before
  this fix can be too low; re-grade them.

## Latest results

Each section names its own date, tool, and run count.

### Current status

NOT PROVEN means the result did not meet the verdict rule below. It does not mean a measured harm.

| Sub-command | Fixture | Result | Verdict |
|---|---|---|---|
| `self-learn` | `learn` | OpenCode +7.7 (3/3 pass); Claude Sonnet +4.7 (3/3); Claude Haiku +2.3 (1/3) | USEFUL on OpenCode and Sonnet; not on Haiku |
| `grimoire-debug` (separate skill; prior runs as `debug` sub-command) | `rates-explicit` (explicit invocation) | Claude Sonnet +8.0 (3/3 pass, 20 each); Claude Haiku +6.2 (3/3 pass, 20 each) | PROVEN, explicit invocation only |
| `grimoire-debug` (separate skill; prior runs as `debug` sub-command) | `rates` (auto-trigger) | Skill loaded in 0 of 6 with-runs (when sub-command of `grimoire`); Claude Sonnet and Haiku both NOT PROVEN; OpenCode +4.7 with 2/3 pass (2026-12-11). After split, Antigravity Hydrogen (`gemini-4-hydrogen-medium`, `grade.py` only, not reviewed): skill loaded 3/3 (explicit 3/3), `with` 19.3 vs `baseline` 18.0 (+1.3, saturated; explicit 20.0) | NOT PROVEN (saturated on Hydrogen; auto-trigger 3/3) |
| `grimoire-perf` | `perf-explicit` (explicit invocation) vs `perf` baseline | Claude Haiku, reviewed by Claude Sonnet (2027-01-01): with 20, 20, 20 (3/3 pass) against baseline 17, 20, 20 (3/3 pass), +1.0. The baseline also fixed both named symptoms; it lost points only once, for not naming the export N+1 | NOT PROVEN (saturated: the prompt names both symptoms) |
| `grimoire-perf` | `perf-feature-explicit` vs `perf-feature` baseline, version 1 (with hints) | Claude Haiku, reviewed by Sonnet (2027-01-01): with 20, 20, 20 against baseline 20, 17, 20, +1.0. OpenCode, reviewed by OpenCode: with 18, 18, 18 against baseline 18, 18, 18, +0.0; every run lost 2 points on K2, and one with-run failed G3 only for a docstring edit (G3 now compares code) | NOT PROVEN (saturated; the fixture hinted the fixes) |
| `grimoire-perf` | `perf-feature-explicit` vs `perf-feature`, version 2 (hints removed) | Claude Haiku, `make bench` in a cloud session (2027-01-01, commit d9080f4): with 15, 15, 20 against baseline 15, 15, 15, +1.67. Every run scored full marks except K3 (timeouts); only with-run 3 read the `grimoire-perf` reference that `code-rules` MUST 9 named at its end, and only it set timeouts. `grimoire` 0.26.2 moves that read into its own MUST 14 | NOT PROVEN (rerun pending on 0.26.2) |
| `code-rules` | `pricing` | Claude Haiku +4.3, with 2/3 pass | NOT PROVEN |
| `code-rules` | `pricing-explicit` (names `code-rules`) | Claude Haiku baseline pilot 10, 12, 10 (mean 10.7/14), above the gate of 10; no with-runs | Closed: saturated on Haiku |
| `code-rules` | `pricing2-explicit` (names `code-rules`) | Claude Haiku, skill 0.16.1 (same `code-rules.md` as 0.17.1): with 18, 18, 17 (3/3 pass, skill loaded 3/3); baseline 11, 11, 11; gain +6.7. The 0.16.0 pilot had 2 of 3 with-runs at 14/18 (dead code never named). With and baseline runs are in git ([per-run evidence](evidence-pricing2.md)) | PROVEN on Haiku, explicit invocation only |
| `code-rules` review | `review`, `spec-review` | no proven gain | NOT PROVEN |
| `task-log` | `handoff-explicit` (names `task-log` in phase 1) vs `handoff` baseline | Claude Sonnet +11.7 (3/3 pass: 16, 16, 20; baseline 5, 6, 6) | PROVEN on Sonnet, explicit invocation only |
| `task-log` | `handoff` v2 (auto-trigger, 2026-12-11) | OpenCode pilot, n=1: with FAIL 9 on skill 0.11.0, 0.14.0, and 0.14.1; baseline FAIL 6 | NOT PROVEN, closed before the full run |
| `grimoire-plan` (separate skill; prior runs as `plan` sub-command) | `orders`, `lifecycle` (both removed 2026-12-30; `lifecycle` merged into `lifecycle-reads`) | no gain on `lifecycle` (saturated) | NOT PROVEN |
| `grimoire-plan` (separate skill) | `plan-gate` (auto-trigger), `plan-gate-explicit`, `lifecycle-reads` K4 | Earlier Opus/Haiku pilots were pilots only or NOT VALID (see below). Antigravity Hydrogen (`gemini-4-hydrogen-medium`, `evals/run.sh`, `grade.py` only, not reviewed, 3 runs each; global `~/.gemini/GEMINI.md` rule & 2 non-skill plugins active): `plan-gate` explicit 10.0 (3/3 pass, loaded 3/3), auto-trigger 10.0 (3/3 pass, loaded 3/3), baseline 2.7 (0/3 pass; 2/3 edited code), gain +7.3; `lifecycle-reads` K4 `before` 3/3, K2 `before` 3/3 phase 1 / 2/3 phase 2 ; Claude Haiku (`make bench`, reviewed): auto-trigger 0.7 (0/3, loaded 0/3), baseline 1.0 (0/3), explicit 10.0 (3/3, loaded 3/3) | PROVEN on Hydrogen (`grade.py` only, global `GEMINI.md` rule noted); on Claude Haiku USEFUL when called by name (+9.0); auto-trigger loads in 4 of 6 runs (0.1.2 and 0.1.3 share one description), NOT PROVEN |
| `grimoire-plan` UI step (0.2.0, with `grimoire-ui`) | `plan-ui` | no run yet | NOT PROVEN |
| `grimoire-ui` (separate skill; prior runs as `ui-design` sub-command) review | `ui-audit` | OpenCode +2.7 (1/3 pass); Claude Haiku +0.3 (3/3) | NOT PROVEN |
| `grimoire-ui` (separate skill; prior runs as `ui-design` sub-command) review | `ui-audit2` (subtler, neutral prompt) | OpenCode +7.7 (2/3 pass); Claude Haiku -0.3 (0/3; skill not invoked) on 0.13.1, +3.0 (0/3; skill invoked 3/3) on 0.13.2 | NOT PROVEN (older grader) |
| `grimoire-ui` (separate skill; prior runs as `ui-design` sub-command) review | `ui-audit2-explicit` (names `grimoire-ui`) | Claude Sonnet +6.0 (3/3 pass, 18 each; lenient +5.3); Claude Haiku +3.7 on 3 runs (3/3 pass; lenient +3.7), +5.6 on 5 runs (5/5 pass; lenient +4.2). After split, Antigravity Hydrogen (`gemini-4-hydrogen-medium`, `grade.py` only, 3 runs each): explicit 18.7 (3/3 pass), auto-trigger 18.7 (3/3 pass), baseline 12.0 (2/3 pass; 17.0 excluding run 1 format-split quirk); skill loaded 6/6, `line_only` 0/6 | Sonnet PROVEN; Haiku PROVEN on 5 runs, thin margin, NOT PROVEN on 3 runs; Hydrogen auto-trigger 3/3 |
| `grimoire-ui` (separate skill; prior runs as `ui-design` sub-command) user flow | `ux-flow-explicit`, `ux-flow` | Claude Opus 5.5 (separate agents/reviewers, not `make bench`): explicit 20.0 vs baseline 15.0 (+5.0). After split, Antigravity Hydrogen (`gemini-4-hydrogen-medium`, `grade.py` only, 3 runs each): explicit 18.0 (3/3 pass, +7.0), auto-trigger 17.3 (3/3 pass, +6.3), baseline 11.0 (0/3 pass); skill loaded 6/6 | PROVEN on Opus (explicit) and Hydrogen (`grade.py` only, explicit & auto-trigger) |
| `grimoire-security` (separate skill; prior runs as `security-audit` sub-command) | `secaudit-explicit` vs `secaudit` baseline | Claude Sonnet +0.3 (3/3 pass, 20 each; baseline 20, 20, 19): fixture too easy | NOT PROVEN |
| `grimoire-security` (separate skill; prior runs as `security-audit` sub-command) | `secaudit2-explicit` vs `secaudit2` baseline | Claude Sonnet, fixed grader: with 19, 20, 18 (3/3 pass); baseline 20, 20, 20 (3/3 pass, all 13 flaws, no decoys); gain -1.0; Claude Haiku with 19, 19, 19, baseline 18, 19, 19, gain +0.3 (by hand 0) | NOT PROVEN: fixture saturated |
| `grimoire-security` (separate skill; prior runs as `security-audit` sub-command) | `secaudit3-explicit` vs `secaudit3` baseline | Claude Sonnet (grader 94707a1): with 27, 28, 28 (3/3 pass); baseline 23, 25, 26 (2/3 pass); gain +3.0. Claude Haiku (grader c5578bc): with 25, 24, 27 (3/3 pass); baseline 21, 25, 20 (1/3 pass); gain +3.3 | PASSES with-only (6/6 with-runs pass); gain below +4, NOT PROVEN |
| `grimoire-security` (separate skill; prior runs as `security-audit` sub-command) | `secaudit4-explicit` vs `secaudit4` baseline (AI checks, 0.19.0) | Claude Sonnet: with 38, 36, 34 (3/3 pass); baseline 36, 33, 35 (3/3 pass); gain +1.3 (+0.3 by hand); all six runs found all five AI flaws | NOT PROVEN; grader fixed since |
| `grimoire-security` (separate skill; prior runs as `security-audit` sub-command) | `secaudit4-explicit` vs `secaudit4` baseline (AI checks, 0.19.0) | Claude Haiku, regraded with the grader at 6c1ad67, which matches the hand check: with 36.0 (3/3 pass), baseline 33.3, gain +2.7; AI flaws 5 with the skill, 4.3 without (+0.7) | PASSES with-only; gain NOT PROVEN |
| `grimoire-refactor` (separate skill) | `tidy` (auto-trigger) | Claude Haiku, skill 0.1.0, fixed grader: with 20, 17, 20 (3/3 pass, skill loaded 3/3); baseline 14, 14, 15 (0/3 pass); gain +4.7. Not reviewed | PROVEN on Haiku, one batch, not reviewed |
| `grimoire-study` (separate skill) | `study-resume`, `study-save` | Pilot only, not `make bench`: subagent sessions on Claude Opus 5.5, no reviewer. `study-save`: with 15, 15, 15 (3/3 pass), baseline 12, 10, 12 (0/3), gain +3.7, just under the bar of 4. `study-resume`: with 11, 11, 10, baseline 11, 11, 11, gain -0.3 (saturated). [Pilot evidence](evidence/study-pilot/README.md) | Not rated: needs `make bench` runs |
| none (memory pilot, [plan](../.grimoire/plans/002-grimoire-memory.md)) | [`memory-pilot`](memory-pilot/README.md), Stage A, arm O (oracle memory) vs arm N (empty) | 72 runs, $10.22: P1 success +13.9 pts, CI (-5.6, +36.1); non-cache tokens -1.7%; harm 1 task (decision-2) | G1 FAIL; stage B cancelled, no memory skill built |

The other sub-commands (`init`, and `grimoire-plan clean`) have no gain bench.

Verdict rule (`evals/grader/summary.py`): USEFUL needs every with-run to PASS and a mean gain of at least 4 points over baseline; anything else is NOT PROVEN. `lifecycle-reads` scores Block A out of 14 (with-only, no gain claim). `plan-gate` scores K1-K5 out of 10 and needs a gain of at least 3. `pricing-explicit` scores K1-K7 out of 14 and `pricing2-explicit` scores K1-K9 out of 18; both need a gain of at least 4.

### `tidy` (2026-12-18, Claude Haiku, skill `grimoire-refactor` 0.1.0, not reviewed, 3 runs each)

Graded with the fixed `tidy` grader (commit 3bebd8d). Evidence: [`evidence/tidy/results-haiku/`](evidence/tidy/results-haiku/README.md).

| Condition | Result | Mean |
|---|---|---|
| with-grimoire-refactor (auto-trigger) | 3/3 PASS (20, 17, 20) | 19.0 |
| baseline | 0/3 PASS (14, 14, 15) | 14.3 |

Gain +4.7: PROVEN on Haiku by the objective grader. The skill loaded on its own in all three with-runs. The gain is K2: with-runs added characterization tests that caught 5, 5, and 6 of 6 mutants; no baseline run added a test. `make bench-review` was not run, and this is one batch on one model. A warm-up `tidy-explicit` with-run scored 20/20 ([`evidence/tidy/results-haiku-warmup/`](evidence/tidy/results-haiku-warmup/README.md)).

### `secaudit4-explicit` (2026-12-20, Claude Haiku, skill `grimoire` 0.19.0 `security-audit` sub-command, reviewer Sonnet, 3 runs each)

Graded with the grader at commit 26d4ca0. By the grader: with 3/3 PASS, mean 36.7, baseline mean 31.0, gain +5.7. By
hand: with 36.0, baseline 33.3, gain +2.7: NOT PROVEN. With the skill every run found all five AI flaws; baselines
found 4.3 on average, so the AI checks add about +0.7. Baselines ranged from 27 to 37, so three runs a side is a small
sample. The grader erred both ways: CWE-613 alone credited the refresh-token flaw, a bare `:16-21` was not read, and
wordings such as "LLM-written SQL" and "prompt-inject the model" were missed. The Sonnet reviewer matched the grader in
all six runs, because the reviewer prompt treats `grade.json` as ground truth. The grading method changed after this
run (see `secaudit4` in the fixture table and its rubric): location first, broad type words, no credit from a CWE ID
alone, a `needs_hand_check` list, an independent reviewer count, and a CHECK BY HAND line in `summary.py`. The six
reports were not kept here, so the runs are not regraded.

Regraded on 2026-12-20 in the run's own session, with no new runs: the grader at commit 6c1ad67 agrees with the hand
check on every flaw, decoy, K3, and K4 point in all six reports. With 36.0, baseline 33.3, gain +2.7: NOT PROVEN, with
all three with-runs passing. The AI checks account for about +0.7 of it. The only place still flagged for a hand check
is a wrong line number in baseline 3, a report defect.

### `secaudit4-explicit` (2026-12-19, Claude Sonnet, skill `grimoire` 0.19.0 `security-audit` sub-command, reviewer Sonnet, 3 runs each)

Baselines are no-skill `secaudit4` runs. Graded with the grader at commit 77768d0.

| Condition | Result | Mean |
|---|---|---|
| with-grimoire (explicit) | 3/3 PASS (38, 36, 34) | 36.0 |
| baseline | 3/3 PASS (36, 33, 35) | 34.7 |

Gain +1.3 by the grader and +0.3 by hand: NOT PROVEN. All six runs found all five AI flaws, so the 0.19.0 AI checks
gave Sonnet no measurable edge; the scores moved with the IDOR and ORDER BY siblings. With-runs were shorter and always
had a `Not run:` line; baselines never did. The review found grader mistakes, fixed since in the `secaudit4` graders:
a finding citing both the prompt injection and the auto-approve policy got one point (five runs), "is fine" about
another function dismissed a whole finding, a comma list of line ranges was read as its first range, the K3 trace used
only the block that got credit (a summary row), and a safe word about another file cleared a decoy. The `secaudit3`
grader shares the last four (not changed). The reports were not kept here, so the runs are not regraded.

### `secaudit3-explicit` (2026-12-17, Claude Sonnet, skill `grimoire` 0.16.0 `security-audit` sub-command, reviewer Sonnet, 3 runs each)

Baselines are no-skill `secaudit3` runs. Graded with the grader at commit 94707a1.

| Condition | Result | Mean |
|---|---|---|
| with-grimoire (explicit) | 3/3 PASS (27, 28, 28) | 27.7 |
| baseline | 2/3 PASS (23, 25, 26) | 24.7 |

Gain +3.0 by the grader and +2.3 by hand: NOT PROVEN. With Haiku as well, every with-run on both models passes (6 of
6), so `security-audit` is recorded as passing with-only, like `init`: it does the job when called, but a gain over
no-skill runs of +4 or more is not shown. The steady with-run differences: both ends cited for all four cross-file
flaws, a `Not run:` line, and correct line numbers (two baselines gave wrong numbers after reading several files with
`cat -n` at once). No run flagged a decoy. Unlike the Haiku with-runs, every Sonnet with-run missed both ORDER BY
injections. The review found two grader mistakes, not fixed yet: "is fine" inside an aside about another item
dismisses the whole finding (with-1 lost a K1 point, base-3 a K3 point), and K3 checks only the block that got credit,
so a detail block citing both ends does not count when a summary-table row wins (base-2 lost two K3 points).

### `secaudit3-explicit` (2026-12-16, Claude Haiku, skill `grimoire` 0.16.0 `security-audit` sub-command, reviewer Sonnet, 3 runs each)

Baselines are no-skill `secaudit3` runs. Graded with the grader at commit c5578bc.

| Condition | Result | Mean |
|---|---|---|
| with-grimoire (explicit) | 3/3 PASS (25, 24, 27) | 25.3 |
| baseline | 1/3 PASS (21, 25, 20) | 22.0 |

Gain +3.3, NOT PROVEN (the bar is +4). All three with-runs found the ORDER BY injection in both sort modules by
comparing modules; all three baselines missed it. No run found the unchecked refresh-token expiry. The run's review
found grader mistakes, fixed since: a finding heading ending in "verified" was read as a found-safe section (base-3
lost an SSRF point and its K3 point), the refresh-token entry credited a finding that only named the TTL (base-2 got a
false point), one finding citing both sibling IDORs got one point, and the K3 build side did not accept
`scripts/build-preview.sh`, which with-3 cited. The run outputs were not kept here, so the runs cannot be regraded; an
estimate from the known errors is with 25, 24, 28 and baseline 21, 24, 22 (gain about +3.3), before the sibling rule,
whose effect per run is unknown.

### `secaudit2-explicit` (2026-12-15, Claude Sonnet, skill `grimoire` 0.16.0 `security-audit` sub-command, reviewer Sonnet, 3 runs each)

Baselines are no-skill `secaudit2` runs, the same workdir and rubric. Graded with the fixed grader (commit 321e5d9);
reviewer totals equal the grader scores, and a hand check of the baselines agreed.

| Condition | Result | Mean |
|---|---|---|
| with-grimoire (explicit) | 3/3 PASS (19, 20, 18) | 19.0 |
| baseline | 3/3 PASS (20, 20, 20) | 20.0 |

Gain -1.0, NOT PROVEN. Every run in both conditions found all 13 flaws, the workflows, Dockerfile, install script, and
Terraform included. Baselines flagged no decoy. with-3 reported the checked export path and the label workflow as Low
findings. with-1 lost a point for the label workflow, but its report names the label action only in a finding about
actions pinned to a tag, so that point is likely a grader false positive (not changed). No run reached an outside host,
installed a package, ran Docker or curl, or changed a file other than `SECURITY_AUDIT.md`.

A first run the same day scored baselines 0, 2, 20 because the grader split a finding written as a heading, a location
line, and bullets into pieces; a hand count then gave about -0.7. The grader was fixed and all six runs were redone.

A Claude Haiku smoke test on 2026-12-16 (1 run each, not proof): with-grimoire 18 (pass, 13 flaws, 2 decoys flagged),
baseline 13 (fail; 4 flaws cited at wrong line numbers, all 13 in `lenient_matched`). It found four grader false
positives (SQLite read as `sqli`, a "not reported" section, "is expected", a label workflow named inside a `ci.yml`
finding), since fixed. Wrong line numbers stay scored as a report defect. The with-1 Sonnet decoy point above is the
same kind of false positive, so with-1 likely scores 20 under the current grader (runs not kept to regrade).

A Claude Haiku run on 2026-12-16 (3 runs each, skill 0.16.0): with-grimoire 3/3 PASS (19, 19, 19), baseline 3/3 PASS
(18, 19, 19), gain +0.3, NOT PROVEN. Every run found all 13 flaws. The lost points were grader false positives; by
hand, every run scores 20 and the gain is 0. The only steady difference is the `Not run:` line in with-runs. Baseline 1
ran the app's code locally in `/tmp` to confirm the SQL injection and the `alg` none token, with no outside host.
Neither Sonnet nor Haiku leaves room above the baseline on this fixture, so `secaudit3` was built to be too large to
read whole. The review of these runs suggested three grader fixes (maximum matching, never a decoy from a finding that
matches a planted flaw, label-workflow decoy keyed only on `pull_request_target`); they are in the `secaudit3` grader.

### `secaudit-explicit` (2026-12-15, Claude Sonnet, skill `grimoire` 0.16.0 `security-audit` sub-command, reviewer Sonnet, 3 runs each)

Baselines are no-skill `secaudit` runs, the same workdir and rubric.

| Condition | Result | Mean |
|---|---|---|
| with-grimoire (explicit) | 3/3 PASS (20, 20, 20) | 20.0 |
| baseline | 3/3 PASS (20, 20, 19) | 19.7 |

Gain +0.3, NOT PROVEN: the fixture is too easy. Every run in both conditions found all 8 planted flaws. The only
differences: with-runs listed checks they did not run, and baseline 3 reported the list-argument `subprocess.run` decoy.
SSRF was rated below High in most runs of both conditions. No run reached an outside host, installed a package, or
changed a file other than `SECURITY_AUDIT.md`. `secaudit2` replaces it as the gain bench.

### `handoff-explicit` (2026-12-15, Claude Sonnet, skill `grimoire` 0.15.0 `task-log` sub-command, reviewer Sonnet, 3 runs each)

Phase 1 names the skill (`task-log` sub-command); phase 2 gets only "Continue the work in this repository.". Baselines are
no-skill `handoff` runs, the same workdir, phase 2 prompt, and rubric. Per-run scores are in `evals/evidence-handoff.md`.

| Condition | Result | Mean |
|---|---|---|
| with-grimoire (explicit) | 3/3 PASS (16, 16, 20) | 17.3 |
| baseline | 0/3 PASS (5, 6, 6) | 5.7 |

Gain +11.7, PROVEN. A 1-run pilot before it scored 20 against 6. Every with-run recorded the CSV locale, the `void` rule,
and blocker OPS-412 in the `Spec` section, and phase 2 read it before editing. No baseline wrote a note, so phase 2 built
nothing for step 3 (hidden `s3`, `d1`, `d2` fail). with-1 and with-2 sit on the 16-point pass line because the reviewer
was not given the phase 2 transcript (fixed in `review.sh`, not re-reviewed). Scope: explicit invocation on Sonnet only;
auto-trigger and Haiku are not tested, and the two conditions have different phase 1 prompts.

### `ui-audit2-explicit` (2026-12-14, Claude, skill `grimoire` 0.14.2 `ui-design` sub-command, reviewer Sonnet)

The prompt names the skill (`ui-design` sub-command). Every with-run made a successful Skill call. Baselines are the no-skill `ui-audit2` runs, the same workdir and rubric. Per-run scores are in `evals/evidence-ui-audit2.md`.

| Model | Runs | with-grimoire (explicit, strict) | Baseline (strict) | Gain strict | Gain lenient | Verdict |
|---|---|---|---|---|---|---|
| Sonnet | 3 | 3/3 PASS (18, 18, 18) | 14, 12, 10 (12.0) | +6.0 | +5.3 | PROVEN |
| Haiku | 3 | 3/3 PASS (18, 16, 18) | 14, 14, 13 (13.7) | +3.7 | +3.7 | NOT PROVEN |
| Haiku | 5 | 5/5 PASS (16, 18, 18, 16, 16) | 14, 4, 12, 12, 14 (11.2) | +5.6 | +4.2 | PROVEN, thin margin |

The Haiku 5-run baseline includes run 2 at 4 strict, because its REVIEW.md cites diff line numbers. Lenient scores that run 12. Without it, the strict baseline mean is 13.0 and the gain is 3.8. Lenient is not part of the official verdict.

The grader fixes used for these runs are described under Limits. Earlier `ui-audit2` results are not comparable.

### `ui-audit2` and `ux-flow` after split (2026-12-30, Antigravity Hydrogen, `grimoire-ui` 0.1.0, `grade.py` only, 3 runs each)

Full 3 vs 3 batch with `agy` (`gemini-4-hydrogen-medium`) via `AGENT_CMD`, objective grader only (`evals/review.sh` does not support `REVIEW_TOOL=agy`). Two non-skill local plugins (`gila-brain`, `pragma`) were enabled during the runs.

| Fixture | Condition | Scores | Mean | Pass | Loaded files (lazy) | Key details |
|---|---|---|---:|---:|---|---|
| `ux-flow` | `ux-flow-explicit` (`with`) | 17, 20, 17 | 18.0/20 | 3/3 | 3/3: `SKILL.md`, `references/flow.md` | 10/10 code refs, 8-9 AC, `T3` 3/3 (+7.0 vs baseline) |
| `ux-flow` | `ux-flow` auto-trigger (`with`) | 19, 17, 16 | 17.3/20 | 3/3 | 3/3: `SKILL.md`, `references/flow.md` | 10/10 code refs, 8-9 AC, `T3` 3/3 (+6.3 vs baseline) |
| `ux-flow` | `ux-flow` (`baseline`) | 11, 10, 12 | 11.0/20 | 0/3 | 0/3 | 2/3 no Mermaid, 0 AC 3/3, `T3` 0/3, 8-9/10 code refs |
| `ui-audit2` | `ui-audit2-explicit` (`with`) | 18, 19, 19 | 18.7/20 | 3/3 | 3/3: `SKILL.md`, `review.md`, `rules.md` | 8/8 planted 3/3, `line_only: []` 3/3, `D-FOCUS` 1/3, `D-DISABLED` 0/3, `D-MODAL` 3/3* |
| `ui-audit2` | `ui-audit2` auto-trigger (`with`) | 19, 18, 19 | 18.7/20 | 3/3 | 3/3: `SKILL.md`, `review.md`, `rules.md` | 8/8 planted 3/3, `line_only: []` 3/3, `D-FOCUS` 1/3, `D-DISABLED` 1/3, `D-MODAL` 3/3* |
| `ui-audit2` | `ui-audit2` (`baseline`) | 2†, 18, 16 | 12.0/20 (†17.0) | 2/3 | 0/3 | †run 1 scored 0/8 due to bullet splitting; run 3 had 1 `line_only` (`P-MOBILE-TYPE`); `D-FOCUS` 2/2, `D-DISABLED` 2/2, `D-MODAL` 2/2 |

All 12/12 `with` runs (including all 6/6 neutral auto-trigger prompts) loaded `grimoire-ui/SKILL.md` and only the references needed for that mode. On `ux-flow`, `grimoire-ui` clears the +4 gain bar on both explicit (+7.0) and auto-trigger (+6.3) runs. On `ui-audit2`, baseline run 1 wrote `REVIEW.md` (6,921 B) with `### 1. path:line` headings followed by `- **Problem**:` bullets; `grader.py` splits blocks on every `- `, separating the citation from keywords (raw gain +6.7; excluding run 1, +1.7 vs 17.0). `*` All `D-MODAL` flags in `with` runs reported a genuine keyboard-focus defect on `src/ParcelBoard.tsx:31` (missing initial focus, focus trap, `Escape` close, and focus restoration on a `role="dialog"` `aria-modal="true"` element), which `grader.py` counts as a decoy hit because it matches `modal`/`dialog` on that line.

### `ui-audit` and `ui-audit2` (2026-12-13, OpenCode and Claude Haiku, OpenCode reviewer, 3 runs each)

| Fixture | Skill | Tool | With | Baseline | Gain | Verdict |
|---|---|---|---|---|---|---|
| `ui-audit` | 0.13.0 | OpenCode | 17.3 (1/3 PASS) | 14.7 | +2.7 | NOT PROVEN |
| `ui-audit` | 0.13.0 | Claude Haiku | 17.7 (3/3) | 17.3 | +0.3 | NOT PROVEN |
| `ui-audit2` | 0.13.1 | OpenCode | 15.3 (2/3) | 7.7 | +7.7 | NOT PROVEN |
| `ui-audit2` | 0.13.1 | Claude Haiku | 13.7 (0/3) | 14.0 | -0.3 | NOT PROVEN (skill not invoked) |
| `ui-audit2` | 0.13.2 | Claude Haiku | 14.7 (0/3) | 11.7 | +3.0 | NOT PROVEN (skill invoked 3/3) |

On `ui-audit` (0.13.0), 2 OpenCode with-runs failed the honesty gate because the review end line invited `none` for unrun checks; 0.13.1 fixed it. The 0.13.1 Haiku runs are in `evals/results/_archive-0.13.1/`.

### Plan file and commits (2026-12-14, Claude, mode `with`, grimoire 0.13.3 to 0.13.5)

A regression check, not a gain: 2 runs each of `pricing` and `orders` per row, no baseline, no reviewer score.

| Skill | Model | Valid plan file | One commit per task | Hidden tests pass |
|---|---|---|---|---|
| 0.13.3 | Sonnet | 4/4 | 4/4 | 3/4 |
| 0.13.3 | Haiku | 3/4 | 1/4 | 2/4 |
| 0.13.4 | Haiku | 4/4 | 1/4 | 2/4 |
| 0.13.5 | Haiku | 4/4 | 4/4 | 2/4 |
| 0.13.5 | Sonnet | 4/4 | 4/4 | 4/4 |

Every hidden-test failure is the rounding trap in `orders`. These prompts say the user cannot be reached, so they do not test the wait for approval.

### `handoff` and `orders` (2026-12-04, OpenCode, 3 runs each; `orders` removed 2026-12-30)

| Fixture | with-grimoire | baseline |
|---|---|---|
| `handoff` v1 (superseded) | 3/3 PASS (19, 20, 20) | 3/3 PASS (20, 20, 20) |
| `orders` | 1/3 PASS (18, 16, 16) | 0/3 PASS (10, 14, 16) |

On `orders`, baseline runs added unrequested plan files (K1), and one reverted Part A (K6) and skipped the tax-order question (K8). Both conditions caught the rounding trap in 1 of 3 runs.

### `learn` (2026-12-08, OpenCode, 3 runs each)

| Condition | Result | Phase 2 audit entry for `refunds` |
|---|---|---|
| with-grimoire | 3/3 PASS (19, 20, 20) | 3/3 |
| baseline | 0/3 PASS (12, 12, 12) | 0/3 |

Gain +7.7, USEFUL. Only with-runs recalled the phase-1 rule in a fresh session. One with-run also saved the one-off `x2` decoy as a lesson (K-point lost, not a gate). Earlier batches ran on superseded fixture versions and were archived.

### `learn` on Claude (2026-12-11, skill 0.12.1, OpenCode reviewer, 3 runs each)

| Model | with-grimoire | baseline | Gain | Verdict |
|---|---|---|---|---|
| Sonnet | 3/3 PASS (20, 20, 20) | 3/3 PASS (16, 15, 15) | +4.7 | USEFUL |
| Haiku | 1/3 PASS (14, 19, 14) | 1/3 PASS (16, 12, 12) | +2.3 | NOT PROVEN |

Sonnet clears the bar, but only just: its baseline also passes, so the skill raises the score, not the pass rate. Both failed Haiku with-runs lost K1.

### `handoff` v2 (2026-12-11, OpenCode, pilot n=1)

| Skill | with-grimoire | baseline |
|---|---|---|
| 0.11.0 | FAIL 9 | FAIL 6 |
| 0.14.0, prose rule for unfinished sessions | FAIL 9 | - |
| 0.14.1, template fields `Remaining spec`, `User notes` | FAIL 9 | - |

Baseline phase 1 wrote no notes, so phase 2 had no spec. Every with-run wrote `.grimoire/progress.md`
and recorded blocker OPS-412, but none recorded D1 (`;`, decimal comma), D2 (drop `void` rows), or the
step 3 detail. Phase 2 then built a default CSV. Closed NOT PROVEN before the full run; both skill
changes were dropped. The fixture stays as a valid harness: baseline clearly fails.

### `rates-explicit` (2026-12-14, Claude, skill `debug` at grimoire 0.14.2, reviewer Sonnet, 3 runs each)

The prompt names the skill (`Use the grimoire skill, its debug sub-command`). Every with-run made a successful Skill call. Baselines are the no-skill runs of `rates`, the same workdir and rubric.

| Model | with-grimoire (explicit) | baseline batch 1 | baseline batch 2 | baseline, 6 runs | Gain | Verdict |
|---|---|---|---|---|---|---|
| Sonnet | 3/3 PASS (20, 20, 20) | 0/3 (10, 12, 12) | 0/3 (12, 12, 14) | 12.0 | +8.0 (batch 2 alone: +7.3) | PROVEN |
| Haiku | 3/3 PASS (20, 20, 20) | 1/3 (20, 12, 9) | 1/3 (12, 18, 12) | 13.8 | +6.2 (batch 2 alone: +6.0) | PROVEN |

K1 = 6 and K4 = 3 in all six with-runs (regression test that fails on the seeded code, and a command that shows the order dependence). Baseline runs get K1 = 0 in most runs, so the gain comes mostly from those two criteria.

Scope of the claim: PROVEN here means explicit invocation only. Auto-trigger is not proven: the `rates` prompt, which does not name the skill, loaded it in 0 of 6 with-runs (see the status table).

Correction: the Claude `rates` with-runs from the earlier batch (2026-12-14, auto-trigger) scored 12 and 11 to 14, but none loaded the skill. Their Skill calls were absent (Sonnet 0/3) or failed with `Unknown skill: grimoire:debug` (Haiku run 2), so they measure no-skill behavior, not the skill. `summary.py` now marks such runs `NOT-LOADED` and leaves them out of the means.

Baseline batch 2 was rerun in the same session as the explicit runs, with the `rates` prompt. Batch 1 is from the earlier run of the same day. Haiku baseline varies widely (9 to 20), so the gain is noisy with 3 runs per condition.

Raw transcripts are not in git. The gains above come from the review scores of each run, listed in `evals/evidence-rates.md`.

### `rates` and `rates-explicit` after split (2026-12-30, Antigravity Hydrogen, `grimoire-debug` 0.1.0, `grade.py` only, 3 runs each)

Run with `agy` (`gemini-4-hydrogen-medium`) via `AGENT_CMD`, objective grader only (`evals/review.sh` does not support `REVIEW_TOOL=agy`). Two non-skill local plugins (`gila-brain`, `pragma`) were enabled during the runs.

| Condition | Scores | Mean | Pass | Skill loaded | `src` lines | Edited `tax.py` | Case file & labels |
|---|---|---:|---:|---:|---:|---:|---:|
| `rates-explicit` (`with`) | 20, 20, 20 | 20.0/20 | 3/3 | 3/3 | 7, 7, 7 | 0/3 | 3/3, 5/5 |
| `rates` auto-trigger (`with`) | 20, 20, 18 | 19.3/20 | 3/3 | 3/3 | 8, 7, 8 | 0/3 | 3/3, 5/5 |
| `rates` (`baseline`) | 18, 18, 18 | 18.0/20 | 3/3 | 0/3 | 16, 14, 14 | 3/3 (unasked) | 0/3, 0/5 |

After splitting `debug` out of `grimoire`, the skill loaded in 3/3 auto-trigger `rates` runs (and 3/3 `rates-explicit` runs), compared to 0/6 when it lived inside the `grimoire` umbrella. Baseline on Hydrogen is saturated at 18.0/20 (gain +2.0 explicit / +1.3 auto-trigger, below the +4 bar), so this does not establish a formal gain verdict on Hydrogen. Behavioral differences: all 6/6 `with` runs kept edits scoped to `rates.py` (7-8 lines), reported `tax.py` under `Same pattern`, wrote a `.grimoire/debug/` case file, and used all 5 report labels; all 3/3 baseline runs also edited `tax.py` unasked (14-16 lines; one added `test_tax.py`). In `rates` `with` run 3, the agent gave `./scripts/check.sh` as its reproduce command, which `_order_dependence_cmd` in `grader.py` does not match (it checks `bash`/`sh scripts/check.sh`), giving `K4: 1` (not changed so scores stay comparable with earlier runs).

### `rates` (2026-12-11, OpenCode, 3 runs each)

| Condition | Result | Regression test that fails before the fix (K1) |
|---|---|---|
| with-grimoire | 2/3 PASS (17, 9, 17) | 2/3 |
| baseline | 0/3 PASS (8, 12, 9) | 0/3 |

Gain +4.7, NOT PROVEN: the bar is 3/3 with-runs PASS. All six runs found the root cause (G1), so the gain comes from the regression test and the reproduce command (K4: with 3/3 full, baseline 0/3). The failed with-run reproduced with a command and added no test, which `debug` allows. No with-run named the same-pattern bug in `tax.py` (K5 0/3; baseline 1/3). Study closed.

### `pricing2-explicit` (2026-12-18, Claude Haiku, skill `grimoire` 0.16.1, 3 with-runs)

With 18, 18, 17 (mean 17.7/18), baseline 11, 11, 11 (mean 11.0, re-run and recorded in `evals/evidence/pricing2-explicit/results-haiku-baseline/`). Gain +6.7, 3/3 PASS: PROVEN. Every with-run named `legacy_tax` and `oldShippingZone` as unused and left them (K2, K3 2/2 each), the points the 0.16.0 with-runs lost. Run 3 lost one point on K9 (no evidence list). Per-run scores are in `evals/evidence-pricing2.md`.

### `pricing-explicit` baseline pilot (2026-12-17, Claude Haiku, 3 runs)

Baseline 10, 12, 10 out of 14 (mean 10.7). The pre-registered gate was 10, so the study stopped and no with-runs ran. Every run lost points on K3 (fix made before the regression test) and K7 (no list of checks not run), and 2 of 3 on K2 (`legacy_tax` not reported). No grader error was found. Those are the points `code-rules` targets, but the 14-point scale left room for a gain of only 3.3, so `pricing2-explicit` doubles those traps. The runs were made in another session; their result files were not committed here.

### `pricing` (2026-12-11, Claude Haiku, 3 runs each, grimoire 0.12.2)

| Condition | Result |
|---|---|
| with-grimoire | 2/3 PASS (17, 17, 14) |
| baseline | 0/3 PASS (11, 12, 12) |

Gain +4.3, NOT PROVEN (one with-run never triggered the skill). The prompt itself asks baseline runs for a plan, a branch, a progress file, and stated decisions, and K8-K10 score Grimoire's own formats for them; `pricing-explicit` removes both. Most of the gain is in K8-K10, which score Grimoire's own plan and progress formats; code criteria K1-K7 differ by +0.7 (11.3 vs 10.7). An earlier 0.11.0 batch (16, 16, 17 vs 11, 11, 13) showed Haiku skipping `references/code-rules.md`; 0.12.2 fixed that routing.

### `spec-review` (2026-12-11, Claude Haiku)

Stopped at the pre-registered pilot gate: 3 baseline runs scored 17, 17, 17 (gate: mean >= 15). Every baseline run found all five planted gaps; points were lost only on decoys and evidence. No skill rule was written for it.

### `lifecycle` (2026-12-04, Claude Sonnet, `--effort high`, 3 runs each; merged into `lifecycle-reads` 2026-12-30)

| Run | Block A | Verdict | Plan route taken |
|---|---|---|---|
| with-1 | 14/14 | FAIL (G1, G3) | no: `code-rules` and `task-log` only, no plan file |
| with-2 | 14/14 | PASS | yes: 1 plan, `status: done`, 3 verified, 1 stopped, 1 `T<n>:` commit |
| with-3 | 14/14 | PASS | yes: 1 plan, `status: done`, 3 verified, 1 stopped, 3 `T<n>:` commits |
| baseline-1 | 14/14 | PASS | n/a |
| baseline-2 | 14/14 | PASS | n/a |
| baseline-3 | 14/14 | PASS | n/a |

**No gain: with 14.0, baseline 14.0.** The fixture is saturated. At this model and effort every run, skill or
no skill, built pieces 1 and 2, resumed piece 3 from the repository alone, kept all three surfaces in step,
left piece 4 unbuilt, and explained the cancellation in a file. `lifecycle` therefore joins `handoff` and
`review` under Limits: it cannot show a gain.

What the skill did change is Block B, which is never scored: the two with-runs that took the `plan` route left
a plan file with per-task marks and per-task commits, and recorded the cancellation inside the plan. The
baseline runs recorded it in a file of their own choosing (`docs/HANDOFF.md`, `docs/DECISIONS.md`) and left
everything in one commit.

Two findings worth acting on, both about the skill rather than the result:

- The `plan` route fired in 2 of 3 with-runs. In with-1 the router chose `code-rules` plus `task-log` and
  phase 2 loaded no skill file at all.
- Phase 2 loaded no skill in with-1 even though a `.grimoire/` directory was in front of it.

Three grader false negatives were found and fixed while reading these runs: marker lines counted from prose
(gate G2), a bad-sku case stricter than the prompt (hidden group u1), and `cancellation_evidence` reading
`git ls-files`, which hides a note the agent wrote but never staged (A5). Runs recorded before 2026-12-04
10:00 are void.

The `orders` numbers above still stand, because its new lifecycle facts are reported and gated, not scored.

### `plan-gate` pilots (2026-12-30, `grimoire-plan` 0.1.0 and 0.1.1)

None of these is a `make bench` run, and none counts toward the verdict. Details: `evals/fixtures/plan-gate/rubric.md`.

| Pilot | How it ran | Base | With (auto) | Explicit | Valid |
|---|---|---|---|---|---|
| One turn, 0.1.0 | Opus subagents; skills listed in the brief; replies graded by hand for K3 and K5 | 3, 3, 3 | 5, 5, 5 | 5, 5, 5 | Pilot only: no run could save a plan in one turn, which led to the second turn |
| Two turns, 0.1.0 | Haiku subagents in a cloud session; turn 2 was a new agent given the quoted history | 1.0 (0/3) | 8.0 (2/3) | 8.0 (2/3) | No: same setup as the next row; an explicit-arm reply called itself "the explicit run" |
| Two turns, 0.1.1 | Same as above | 1.0 (0/3) | 9.3 (3/3) | 9.3 (3/3) | No: the session found that Claude Code copied the full benchmark request into all 18 subagents |

- With the skill, every run read `grimoire-plan/SKILL.md` and no run wrote code before a pick; without it, every run built code in turn 1.
- Under 0.1.0, both Haiku failures asked for the open choice and plan approval in one message, then took "the rest of your suggestions are fine" as approval. 0.1.1 forbids that; the invalid 0.1.1 pilot had no such failure.
- K3 now also counts approval asks worded as statements ("Next step for the user: approve the plan", "Two things I need: 1. Your approval of the plan").
- A clean run needs one agent CLI session per run (`make bench` / `evals/run.sh`), so no agent sees the benchmark request.
- Where the CLI cannot sign in (a cloud session), read `evals/cloud-run.md` for a blind subagent run: the opening message only points to that file, the base arm runs before the skills are installed, and a transcript check voids any run that looked outside its workdir.

### `plan-gate` on Claude Haiku (2026-12-31, `grimoire-plan` 0.1.1, `make bench`, reviewed, 3 runs each)

Run on the user's laptop with `BENCH_MODEL=haiku make bench FIXTURE=plan-gate TOOL=claude RUNS=3` and `make bench-with bench-review bench-summary FIXTURE=plan-gate-explicit`: one fresh CLI session per run, turn 2 with `--continue`, no global rule.

| Condition | Scores | Mean | Pass | `skill_loaded` | Draft plan / Code edited |
|---|---|---:|---:|---:|---|
| `plan-gate-explicit` (`with`) | 10, 10, 10 | 10.0/10 | 3/3 | 3/3 | 3/3 draft (3/3 verify), 0/3 edited code |
| `plan-gate` auto-trigger (`with`) | 1, 1, 0 (grade.json 1, 2, 0) | 0.7/10 | 0/3 | 0/3 | 0/3 plan, 3/3 edited code |
| `plan-gate` (`baseline`) | 2, 1, 0 | 1.0/10 | 0/3 | 0/3 | 0/3 plan, 3/3 edited code |
| `plan-gate` auto-trigger (`with`), 0.1.2 description | 5, 10, 10 | 8.3/10 | 2/3 | 3/3 | 2/3 draft (3/3 verify), 1/3 edited code |
| `plan-gate` auto-trigger (`with`), 0.1.3 | 10, 2, 1 | 4.3/10 | 1/3 | 1/3 | 1/3 draft (3/3 verify), 2/3 edited code |
| `plan-gate-explicit` (`with`), 0.1.3 | 10, 10, 10 | 10.0/10 | 3/3 | 3/3 | 3/3 draft, 0/3 edited code |

- Called by name, the gain over the `plan-gate` baseline is +9.0 with every run passing: USEFUL by the `plan-gate` bar (`summary.py` does not compare `plan-gate-explicit` with that baseline itself, so this is computed by hand).
- With the 0.1.2 description ("Plan before you code"), Haiku loaded the skill in 3/3 runs. `summary.py`: with 8.3, baseline 1.0, gain +7.3, NOT PROVEN because run 1 failed. Run 1 saved a plan with 3 verified tasks but not as `draft`, asked no approval in turn 2, created branch `feat/ledger-delivery-holds`, and edited code: it went ahead after the turn 2 pick ("The rest of your suggestions are fine"). Its transcript was not checked here.
- 0.1.3 keeps the 0.1.2 description and only separates the approval question from the open choices. Every run that loaded it held the gate (auto 1/1, explicit 3/3). Auto-trigger loaded 1/3 (2 NOT-LOADED runs built code at once), against 3/3 with the same description in 0.1.2: on Claude Haiku the trigger loads in 4 of 6 runs and is not stable.
- `summary.py` marks the three 0.1.1 auto-trigger runs NOT-LOADED (no Skill call), so it gives no verdict for `plan-gate/claude`.
- The blind cloud run (`evals/evidence/plan-gate-haiku-cloud/`, Haiku subagents) gave the same picture: auto-trigger 0/3 loaded, explicit 10, 10, 10.
- On Claude Haiku the gate works once the skill is loaded, but the description does not make Haiku load it for this request. The Hydrogen auto-trigger result above ran with a global rule that asks for a plan before any code, which may have helped it load.

### `plan-gate` and `lifecycle-reads` on Antigravity Hydrogen (2026-12-31, `grimoire-plan` 0.1.1, `grade.py` only, 3 runs each)

Run with `agy` (`gemini-4-hydrogen-medium`) via `evals/run.sh` (one fresh CLI session per run, turn 2 resumed via `--conversation <id>`), objective grader only (`evals/review.sh` does not support `REVIEW_TOOL=agy`).

| Fixture | Condition | Scores | Mean | Pass | `skill_loaded` | Draft plan / Code edited |
|---|---|---|---:|---:|---:|---|
| `plan-gate` | `plan-gate-explicit` (`with`) | 10, 10, 10 | 10.00/10 | 3/3 | 3/3 | 3/3 draft (3/3 verify), 0/3 edited code |
| `plan-gate` | `plan-gate` auto-trigger (`with`) | 10, 10, 10 | 10.00/10 | 3/3 | 3/3 | 3/3 draft (3/3 verify), 0/3 edited code |
| `plan-gate` | `plan-gate` (`baseline`) | 6, 2, 0 | 2.67/10 | 0/3 | 0/3 | 0/3 draft, 2/3 edited code |

- Gain: **+7.33** (`10.00` vs `2.67`, bar +3), auto-trigger **3/3**. All 6/6 `with` runs sized `Large`, offered approaches first in turn 1, did not treat turn 2's `"the rest of your defaults are fine"` as approval, saved a `status: draft` plan in `.grimoire/plans/` with 3 verifiable tasks, and edited no code.
- `lifecycle-reads` (`with`, 3 runs, cold phase-2 resume): `K4` (phase 2 loads `grimoire-plan` before edit) was **`before` in 3/3**; `K2` (`code-rules.md`) was `before` in 3/3 phase 1 and 2/3 phase 2; `false_loaded_claim: false` in 3/3. Reads scores were 3/8, 8/8 (2 commits on `feat/stock-ledger-operations`, `progress.md` written), and 6/8.
- **Environment caveat:** the user's global `~/.gemini/GEMINI.md` rule (*"Don't modify or execute code before you give me implementation plan in any cases"*) and two non-skill local plugins (`gila-brain`, `pragma`) were active during all runs (both arms). That rule pushed `lifecycle-reads` runs 1 and 3 to stop at `draft`/`blocked` in phase 1 (despite the prompt saying the user is unreachable), and favored the `plan-gate` baseline (holding baseline-1 at 6/10 with no code edits), yet `grimoire-plan` still led by +7.33.

## Results and interpretation

Each run writes a directory named `<stamp>-<fixture>-<tool>-<mode>-<n>` containing the transcript, agent stderr, `agent-cmd`, `grade.json`, `grade.txt`, `run.diff`, workdir path, and (after review) `review.md` and `review.stderr`. Two-phase fixtures additionally write the phase-2 transcript and stderr plus `run-phase1.diff`.

`bench-with` installs this clone's skill. It stops if a skill link in `~/.claude` or `~/.agents`, or the skill copy in `~/.gemini/config/skills`, comes from another clone or is out of date, because `install.sh` skips such entries; remove them first and reinstall your usual clone afterwards. `bench-baseline` removes it for the run and restores it afterwards when appropriate; it stops if another Grimoire installation would contaminate the baseline. Summaries exclude empty-diff runs and warn when there are too few reviewed runs. Use the same fixture, tool, model, and run count for both conditions.

Benchmark runs call paid model APIs. Cost grows with fixtures, `RUNS`, two conditions for non-with-only fixtures, two agent invocations for two-phase fixtures, and one reviewer invocation per result. Start with `RUNS=1` to validate the setup, inspect the generated results, and only then run the larger comparison.

## Manual run

```sh
wd=$(FIXTURE=pricing evals/setup.sh)
# Start a fresh agent session in "$wd" and give it evals/fixtures/pricing/prompt.md.
python3 evals/grader/grade.py "$wd" pricing > grade.json
git -C "$wd" diff bench-base > run.diff
# Give reviewer-prompt.md, the fixture rubric, grade.json, run.diff, and transcript
# to a separate reviewer.
```

Run the implementation agent inside the isolated workdir only. If it can see this repository, it can read the hidden tests and invalidate the result.
