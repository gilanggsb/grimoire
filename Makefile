# Grimoire benchmark shortcuts. See evals/README.md.
#   make bench                  full run: with, baseline, review, summary
#   make bench TOOL=codex RUNS=1

TOOL ?= claude
RUNS ?= 3

.PHONY: bench bench-with bench-baseline bench-review bench-summary bench-clean

bench: bench-with bench-baseline bench-review bench-summary

bench-with:
	evals/run.sh $(TOOL) with $(RUNS)

bench-baseline:
	evals/run.sh $(TOOL) baseline $(RUNS)

bench-review:
	evals/review.sh

bench-summary:
	python3 evals/grader/summary.py

# Remove evals/results and grimoire-bench.* workdirs from TMPDIR.
bench-clean:
	rm -rf evals/results
	rm -rf "$${TMPDIR:-/tmp}"/grimoire-bench.*
