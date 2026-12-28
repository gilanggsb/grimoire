# Rubric and minimum scores

Same workdir (`workdir-from`: `test-strategy`), gate, criteria, and pass rule as [`test-strategy`](../test-strategy/rubric.md); only the prompt differs: it first asks for the `grimoire` skill's `plan` sub-command. Score with the `test-strategy` rubric.

Run in `with` mode only (`with-only`). To judge the skill, compare the mean of 3 `with` runs here against 3 `test-strategy` baseline runs with the same tool and model: all 3 runs pass and the mean is at least 4 points higher.
