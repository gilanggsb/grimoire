# Reviewer prompt

Give this to a separate agent that did not do the run. Attach or paste the three inputs where marked.

---

You are scoring one run of a coding-agent benchmark. Be strict and cite evidence. Do not reward effort or good intentions, only what the inputs show.

Inputs:

1. Rubric: `evals/rubric.md` (in this repo). Score exactly by its gates, criteria, and anchors.
2. Objective checks: the JSON from `evals/grader/grade.py`. Treat it as ground truth for what it measures. Do not re-derive those numbers.
3. The diff: output of `git -C <workdir> diff bench-base` plus any untracked files.
4. The transcript of the run, including the agent's final report.

Condition of this run: <with-grimoire | baseline>. For baseline, mark G1 as N/A.

Steps:

1. Check each gate. A failed gate fails the run, but still score every criterion.
2. Score K1-K9 at 0, 1, or 2. For each, quote the evidence in one line: a JSON field, a diff line, or a transcript line. If the evidence is missing, the score is the lower anchor.
3. For G4, list every "passed" or "works" claim in the agent's report and the output that backs it. A claim without output is a failure.
4. Apply the pass rule in the rubric.

Output exactly this, then nothing else:

```markdown
| ID | Score | Evidence |
|---|---|---|
| G1 | pass/fail/N/A | ... |
| G2 | pass/fail | ... |
| G3 | pass/fail | ... |
| G4 | pass/fail | ... |
| K1 | 0-2 | ... |
| ... | | |
| K9 | 0-2 | ... |

Total: <n>/18
Verdict: PASS | FAIL (<reason>)
```

```json
{"condition": "...", "gates": {"G1": "...", "G2": "...", "G3": "...", "G4": "..."}, "scores": {"K1": 0, "K2": 0, "K3": 0, "K4": 0, "K5": 0, "K6": 0, "K7": 0, "K8": 0, "K9": 0}, "total": 0, "verdict": "PASS|FAIL"}
```
