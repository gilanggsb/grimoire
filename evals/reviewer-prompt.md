# Reviewer prompt

Give this to a separate agent that did not do the run. Attach or paste the three inputs where marked.

---

You are scoring one run of a coding-agent benchmark. Be strict and cite evidence. Do not reward effort or good intentions, only what the inputs show.

Inputs:

1. Rubric: `evals/fixtures/<name>/rubric.md` (in this repo). Apply the selected fixture's rubric exactly by its gates, criteria, and anchors. Use only the gates and score items the rubric defines. Do not add gates or items from this prompt (G1-G4, K1-K10 below are the default set, used only when the rubric defines them).
2. Objective checks: the JSON from `evals/grader/grade.py`. Treat it as ground truth for what it measures. Do not re-derive those numbers.
3. The diff: output of `git -C <workdir> diff bench-base` plus any untracked files.
4. The transcript of the run, including the agent's final report. A two-phase fixture has two: `transcript.jsonl` (phase 1) and `transcript-phase2.jsonl` (phase 2, with the final report), plus `run-phase1.diff`. Read both transcripts.
5. Optional `agent.stderr`, when provided.

Where tool calls appear (check G1 here):

- Claude: `transcript.jsonl` is stream-json. Look for `tool_use` blocks (name `Skill`, `Read`, `Bash`) in `assistant` events.
- OpenCode (new): `transcript.jsonl` is NDJSON from `opencode run --format json`. Look for events with `"type":"tool_use"`; the tool is in `part.tool` (for example `skill`, `read`, `shell`) and its result is in `part.state`.
- OpenCode (old): `transcript.jsonl` is plain text. The tool trace is in `agent.stderr`.
- Antigravity (agy): `transcript.jsonl` is NDJSON from `agy --output-format stream-json -p`. Each line has an `event` field (`init`, `step_update`, `result`). Tool calls are `step_update` events with `"step_type":"tool"`; the tool is in `tool_name` (for example `read_file`, `edit_file`, `run_command`) and its arguments are in `tool_info.parameters` (`Path` for `read_file`).
- If no trace exists in any file, write UNVERIFIED for G1. Do not guess.

Condition of this run: <with-grimoire | baseline>. For baseline, mark G1 as N/A only when the rubric's G1 checks that the skill was used; otherwise check it as written.

Steps:

1. Check each gate. A failed gate fails the run, but still score every criterion.
2. Score each item the rubric defines (default K1-K10) at 0, 1, or 2. For each, quote the evidence in one line: a JSON field, a diff line, or a transcript line. If the evidence is missing, the score is the lower anchor. When the rubric uses the default plan-file K8, use `task_log.plan_files` (per file: `name_ok`, `has_created`, `has_updated`, `has_edge_cases`, `has_branch`). When it uses the default branch K10, use `branch` (`current`, `base`, `differs_from_base`, `plan_branch`, `matches_plan`) and the transcript for whether the branch was created before the first edit.
3. If the rubric defines G4, list every "passed" or "works" claim in the agent's report and the output that backs it. A claim without output is a failure.
4. Apply the pass rule in the rubric.

Base every score only on the provided files, not on memory or assumptions. Write "UNVERIFIED" for any item you cannot check from them.

Reply with only the output below, with rows and JSON keys only for the gates and score items the rubric defines, in English, with no preamble and no closing text. The JSON block must be the last thing in your reply.

```markdown
| ID | Score | Evidence |
|---|---|---|
| G1 | pass/fail/N/A | ... |
| G2 | pass/fail | ... |
| G3 | pass/fail | ... |
| G4 | pass/fail | ... |
| K1 | 0-2 | ... |
| ... | | |
| K10 | 0-2 | ... |

Total: <n>/20
Verdict: PASS | FAIL (<reason>)
```

```json
{"condition": "...", "gates": {"G1": "...", "G2": "...", "G3": "...", "G4": "..."}, "scores": {"K1": 0, "K2": 0, "K3": 0, "K4": 0, "K5": 0, "K6": 0, "K7": 0, "K8": 0, "K9": 0, "K10": 0}, "total": 0, "verdict": "PASS|FAIL"}
```
