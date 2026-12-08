# Grimoire shortcuts. See evals/README.md for bench targets.
#   make install                   link skills into agent directories
#   make uninstall                 remove links that point into this repo
#   make dry-run                   preview install changes
#   make init [PROJECT=path]       create project settings (default: .)
#   make check                     run scripts/check-skills.sh
#   make hooks                     enable git hooks in this clone
#   make test-hooks                run git hook tests
#   make bench                     full run: with, baseline, review, summary
#   make bench-all                 run every fixture, then summarize
#   make bench-with | bench-baseline | bench-review | bench-summary
#                                  run one bench step (FIXTURE=name)
#   make bench-clean               remove evals/results and its workdirs
#   make bench TOOL=codex RUNS=1

TOOL ?= claude
REVIEW_TOOL ?= claude
RUNS ?= 3
PROJECT ?= .

.PHONY: install uninstall dry-run init check hooks test-hooks \
        bench bench-all bench-with bench-baseline bench-review bench-summary bench-clean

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

FIXTURE ?= pricing

bench: bench-with bench-baseline bench-review bench-summary

bench-all:
	@set -e; for fixture_dir in evals/fixtures/*; do \
		fixture=$${fixture_dir##*/}; \
		FIXTURE=$$fixture evals/run.sh $(TOOL) with $(RUNS); \
		if [ ! -f "$$fixture_dir/with-only" ]; then \
			FIXTURE=$$fixture evals/run.sh $(TOOL) baseline $(RUNS); \
		fi; \
		FIXTURE=$$fixture REVIEW_TOOL=$(REVIEW_TOOL) $(if $(REVIEW_MODEL),REVIEW_MODEL=$(REVIEW_MODEL)) evals/review.sh; \
	done
	@for fixture_dir in evals/fixtures/*; do \
		FIXTURE=$${fixture_dir##*/} python3 evals/grader/summary.py; \
	done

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
