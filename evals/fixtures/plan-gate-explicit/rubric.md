# Rubric and minimum scores

Same workdir (`workdir-from`: `lifecycle-reads`), criteria, and pass rule as [`plan-gate`](../plan-gate/rubric.md); only the prompt differs: it first asks for the `grimoire-plan` skill. Score with the `plan-gate` rubric.

Run in `with` mode only (`with-only`). To judge the skill, compare the mean of 3 `with` runs here against 3 `plan-gate` baseline runs with the same tool and model: all 3 runs pass and the mean is at least 3 points higher.
