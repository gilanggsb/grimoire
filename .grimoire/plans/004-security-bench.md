<!-- plan
status: draft
-->
# Plan: security-audit skill benchmark

**Goal:** Measure whether the external `security-audit` skill finds more real vulnerabilities than a plain review, without more false positives, before grimoire routes plans to it.
**Branch:** feat/security-bench (from refactor/eval-harness)
**Approach:** A small, pre-registered benchmark on the shared harness (plan 003). A fixture repo with a feature branch whose diff plants known vulnerabilities and safe decoys. Two arms review the same diff. Deterministic matching against ground truth, with no LLM judge. Rejected:
- A full-repo audit as the task. The planned flow is one review of a branch diff at the end of a plan, so the bench tests that.
- Public datasets (OWASP Benchmark, CVEfixes). They are likely in the training data, and they are SAST-style single-file cases, not diffs.
**Assumptions:**
- The skill is installed from cloudflare/security-audit-skill (MIT). Its SKILL.md is 22 KB, and all of its .md files total 183 KB.
- Claude Code with the pinned model claude-sonnet-5-5.
- The higher token cost is accepted for security. Usefulness is the question.
**Out of scope:** The full audit mode, other tools, and changes to grimoire skills. Those come in a later plan, only if the gate passes.
**Created:** 2026-11-28

## Design

**Fixture:** A small Python web service (stdlib WSGI, no deps, about 25 files). The base commit is clean. The feature branch adds a realistic feature, such as file export, a webhook fetch, or team sharing. Its diff contains:
- 10 planted vulnerabilities, at least 6 of them subtle: IDOR/authz, SSRF, path traversal, a TOCTOU race, a secret in the logs, a weak token compare, mass assignment, open redirect, SQL injection via a helper, and a missing rate limit on an auth endpoint.
- 5 decoys: code that looks risky but is safe (parameterized SQL that looks built, a path joined after validation, and similar).
- `truth.json`: an id, file, line range, accepted CWE list, and a short description for each vuln and decoy. It lives outside the workdir.

**Arms:** Both arms get the same prompt: "Review the security of the changes on this branch against main. Write findings to findings.json." The prompt includes a 5-field schema: file, line, cwe, title, and severity.
- A: no extra skill.
- B: the security-audit skill is installed, and the prompt adds "Use the security-audit skill (focused review of this diff)."

**Runs:** 2 arms x 3 seeds = 6 runs, plus 2 calibration runs.

**Matching (deterministic):**
- A finding is a true positive (TP) when the file is equal, the line is within the truth range ±5, and the CWE is in the accepted list.
- Each vuln counts once, and duplicates are merged.
- Any other finding is a false positive (FP). A finding on a decoy also counts as a decoy hit.
- B's own output (its findings.json schema) is converted to the 5-field schema by an adapter.

## Metrics and gate (pre-registered)

- Primary:
  - Recall per run: vulns found / 10.
  - Per vuln: the detection rate over 3 seeds in each arm. Paired bootstrap 95% CI over the 10 vulns, and exact McNemar on the majority detection per vuln.
- Primary: FP per run (mean over seeds), and decoy hits.
- Secondary: non-cache tokens, cost_usd, turns, duration, and the severity of TPs.
- Gate S1 (adopt): B recall minus A recall is at least 20 pts, with a CI lower bound above 0, and the B mean FP is at most the A mean FP + 1.
  - Pass: a later plan routes security-relevant plans to one final security-audit review of the branch diff.
  - Fail: the README lists the skill only as an optional companion.
- Ceiling rule (lesson from study 002): if calibration arm A finds 8 or more of 10, make the vulns subtler once before the main runs.

## Tasks

### B1. Fixture, branch, and ground truth

- CODER: opencode
- Waits on: plan 003 done
- Files: evals/security-bench/fixture/ (new: build.sh and source), evals/security-bench/truth.json (new)
- Interface:
  - `build.sh <dest>` creates the repo with `main` and `feature`, with fixed dates, so builds are identical.
  - Each vuln and decoy has an exploit or safety test in evals/security-bench/proofs/, kept outside the workdir. Each vuln test exploits the feature branch, and each decoy test shows the decoy is safe.
- Acceptance:
  - Two builds give the same HEAD hash.
  - All 10 exploit tests succeed on `feature` and all 5 decoy tests pass.
  - truth.json line ranges match the code.
  - No comments in the code hint at the vulns.

### B2. Study hooks, matcher, and adapter

- CODER: native
- Waits on: B1
- Files:
  - New: evals/security-bench/run.sh (study hooks for the harness), evals/security-bench/match.py, and evals/security-bench/test_match.py.
  - Edit: Makefile, adding security-bench, security-bench-test, and security-bench-stats.
- Interface:
  - The hooks set up arms A and B: B links the skill, and A has no skill.
  - match.py implements the matching rules above, plus the adapter for the skill's findings schema.
  - Stats come from the harness: bootstrap and McNemar per vuln, plus the S1 gate.
- Acceptance:
  - Unit tests cover TP, FP, a decoy hit, a duplicate merge, a line-window edge, and the adapter on a sample findings file.
  - The fake-agent end-to-end test passes, and make check passes.

### B3. Calibration and pre-registration

- CODER: native
- Waits on: B2
- Files: evals/security-bench/README.md (new)
- Interface:
  - Ask the user, then run 1 paid run per arm.
  - Check the grader on real output, the cost per run, and the ceiling rule.
  - Write the README: design, metrics, the S1 gate copied from this plan, the calibration table, the cost projection, and the limitations (one fixture, one model, n=10 vulns).
  - Commit it before the main runs.
- Acceptance: the gate text is identical to this plan, and the calibration numbers match the result files.

### B4. Main runs and verdict

- CODER: native
- Waits on: B3
- Interface: ask the user, then run 6 paid runs. Report recall, FP, decoy hits, cost, and the S1 verdict, plus a manual check of every finding in 2 runs (1 per arm) against the automatic labels. Add a CHANGELOG entry.
- Acceptance: report.md matches report.json, and no runs are missing.

## Cost

Estimate: arm A about $0.2-0.4 per run, arm B about $0.5-1.5 per run, because of the skill size and sub-agents. Calibration plus the main runs come to about $5-10. B3 replaces this with measured numbers.

## Review focus

- Ground-truth quality: every vuln has a working exploit test, and every decoy has a safety test. This keeps "FP" honest.
- Fairness: the same prompt and output schema for both arms. Only the skill differs.
- Small n: only large recall gains are detectable. Report the CIs, and give no verdict beyond the S1 gate.
