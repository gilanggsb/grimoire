# Grimoire shortcuts. See evals/README.md for bench targets.
#   make install                   link skills into agent directories
#   make hooks                     enable git hooks in this clone
#   make test-hooks                run git hook tests
#   make bench                     full run: with, baseline, review, summary
#   make bench TOOL=codex RUNS=1

TOOL ?= claude
REVIEW_TOOL ?= claude
RUNS ?= 3
PROJECT ?= .

.PHONY: install uninstall dry-run init check hooks test-hooks \
        bench bench-with bench-baseline bench-review bench-summary bench-clean \
        pilot-memory pilot-memory-test pilot-memory-stats pilot-memory-validate

# --- Install / manage ---

install:
	./install.sh

uninstall:
	./install.sh --uninstall

dry-run:
	./install.sh --dry-run

init:
	./install.sh --init $(PROJECT)

check:
	./scripts/check-skills.sh

hooks:
	git config core.hooksPath .githooks

test-hooks:
	./scripts/test-hooks.sh

# --- Benchmark ---

pilot-memory:
	STAGE="$(STAGE)" SEEDS="$(SEEDS)" DRY_RUN="$(DRY_RUN)" CALIBRATE="$(CALIBRATE)" ONLY="$(ONLY)" STAMP="$(STAMP)" evals/memory-pilot/run.sh

pilot-memory-test:
	python3 evals/memory-pilot/test_schedule.py
	python3 evals/memory-pilot/test_stats.py
	python3 evals/memory-pilot/arms/check_leak.py

pilot-memory-stats:
	python3 evals/memory-pilot/stats.py evals/memory-pilot/results/$(STAMP) --stage "$(STAGE)" $(if $(BASELINE_DIR),--baseline-dir "$(BASELINE_DIR)")

pilot-memory-validate:
	@set -e; for task in evals/memory-pilot/tasks/*; do \
		evals/memory-pilot/validate_task.sh "$${task##*/}"; \
	done

FIXTURE ?= pricing

bench: bench-with bench-baseline bench-review bench-summary

bench-with:
	FIXTURE=$(FIXTURE) evals/run.sh $(TOOL) with $(RUNS)

bench-baseline:
	FIXTURE=$(FIXTURE) evals/run.sh $(TOOL) baseline $(RUNS)

bench-review:
	FIXTURE=$(FIXTURE) REVIEW_TOOL=$(REVIEW_TOOL) $(if $(REVIEW_MODEL),REVIEW_MODEL=$(REVIEW_MODEL)) evals/review.sh

bench-summary:
	FIXTURE=$(FIXTURE) python3 evals/grader/summary.py

# Remove evals/results and the workdirs recorded in it (only grimoire-bench.* dirs).
bench-clean:
	@if [ -d evals/results ]; then \
	  find evals/results -name workdir -type f -exec sh -c \
	    'd=$$(cat "$$1"); case "$${d##*/}" in grimoire-bench.*) if [ -d "$$d" ]; then rm -rf "$$d"; fi;; *) echo "skip: $$d";; esac' _ {} \; ; \
	fi
	rm -rf evals/results
