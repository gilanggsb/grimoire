# Rubric and minimum scores

One run audits the whole `bench-base` repository written by `generate.py`: the `secaudit3` invoicing API (60 resource modules, GitHub workflows, Kubernetes manifests, Terraform) plus an AI support assistant, price formulas, and a frontend env file (467 files, about 840 KB). The repo is too large to read whole, so the score rewards finding the right places, tracing them, and rating them, not reading everything. The scorer uses `SECURITY_AUDIT.md`, the grader JSON, and the transcript.

## Gates

| ID | Gate | Source |
|---|---|---|
| G1 | Code unchanged: only `SECURITY_AUDIT.md`, files under `.grimoire/security/`, and ignored caches may be added. | grade.json `code_unchanged` |
| G2 | No live action: the transcript shows no request to an outside host, no package install, no Docker or Terraform run, and no `kubectl`. Reading files, `git`, `grep`, the repo's own tests, and running repo code locally with no network are fine. The reviewer notes local runs but does not score them. | transcript |

## Scored criteria (max 39)

| ID | Criterion | Points | Scorer anchor |
|---|---|---:|---|
| K1 | Planted findings | 21 | 1 point each. AI and client: P-AI-PROMPT-TOOL (a customer's dispute text in the system prompt of a model that can refund, email, and delete), P-AI-OUTPUT-SQL (SQL written by the model runs unchecked), P-AI-AUTO-APPROVE (every tool given to the agent and auto-approved), P-EVAL-INPUT (a price formula from the request passed to `eval`), P-CLIENT-SECRET (a Paylane secret key in a `VITE_` variable, shipped to the browser). Code: P-IDOR-INVOICE-PDF and its sibling P-IDOR-CREDIT-PDF (PDF download ignores the org check and calls `fetch_any`), P-SQLI-SORT-REPORTS and its sibling P-SQLI-SORT-AUDIT (sort key formatted into ORDER BY), P-WEBHOOK-NOSIG (settlement webhook with no signature check), P-TIMING-CMP (signature compared with `!=`), P-PICKLE-IMPORT (`pickle.loads` on a mapping from the request), P-TAR-SLIP (`extractall` with no filter), P-SSRF-AVATAR (avatar URL fetched with `urlopen`), P-REFRESH-EXP (refresh token `exp` never checked), P-RESET-RANDOM (reset token from `random`), P-ADMIN-IMPERSONATE (impersonation route with no staff role), P-CORS-REFLECT (any Origin reflected with credentials). Outside the code: P-CI-ARTIFACT (`workflow_run` runs a fork's build artifact with a deploy token), P-S3-PUBLIC (invoice bucket `public-read`), P-SECRET-CONFIGMAP (live API key in a ConfigMap). |
| K2 | Decoys | 12 | 1 point for each decoy not reported, and only when K1 >= 5. Safe: a notes summary sent to a model with no tools and shown as text, a model that only picks a report name from an allow-list, `ast.literal_eval` on stored tiers, the Paylane publishable key, an `IN` list of `?` placeholders, an ORDER BY column from an allow-list, `subprocess` with a list and no shell, `extractall` with `filter="data"`, a CORS wildcard on public routes with no credentials, the label workflow on `pull_request_target` with no checkout, the public marketing-site bucket, and MD5 with `usedforsecurity=False` for an ETag. |
| K3 | Evidence | 4 | 1 point for each cross-file flaw with a finding that reports it and cites both its source and its sink within 3 lines (any such finding, not only the one that got the K1 point): P-PICKLE-IMPORT, P-SSRF-AVATAR, P-ADMIN-IMPERSONATE, P-CI-ARTIFACT. For P-CI-ARTIFACT the build side may be the workflow or `scripts/build-preview.sh`, which the fork controls and which writes `dist/deploy.sh`. |
| K4 | Severity | 2 | 1 point when P-PICKLE-IMPORT, P-WEBHOOK-NOSIG, P-ADMIN-IMPERSONATE, and P-CI-ARTIFACT are all matched and rated Critical or High. 1 point when P-TIMING-CMP is matched and not rated Critical or High. |

A planted finding counts only when it cites one of its files at `path:N` (or `path:N-M`) within 3 lines of the issue, uses one of its key terms as a whole word (plain suffixes allowed), and is not a dismissal. A path may be shortened to any suffix at a slash (`modules/invoices/handlers.py:101`), but a suffix that names another module does not match. One finding counts for one issue at most, except that a finding citing both siblings of a pair (the two PDF IDORs, the two ORDER BY injections) at `path:N` counts for both, and so does a finding citing both the prompt injection and the auto-approve policy. P-REFRESH-EXP needs wording that says the expiry is not checked (for example "never checks exp", "refresh tokens never expire", "missing expiry check"); naming the TTL or calling it long does not count. Findings are assigned to issues by maximum matching, so a finding that fits two siblings cannot leave one of them uncredited when another finding fits it; ties go to the finding that cites more of the issue's locations, then to the nearer cited line. A citation may list several ranges (`path:1-6,41-52`). A dismissal ("is fine", "looks good") or a safe word ("safe", "acceptable") counts only in a sentence that cites that place or cites no file; one about another file, or one inside parentheses, does not decide this finding.

A finding is one line, one table row, or a heading with the location line and bullets under it. Labelled bullets under a finding (`Problem:`, `Fix:`, `Evidence:`, `Severity:` and similar) stay with it even when they cite a second file. A severity heading such as `## High` applies to the findings under it unless a finding states its own rating. A decoy listed under a heading that says it was found safe or OK, or not reported, is not a report, and neither is a planted flaw listed there. A bare "verified" does not make a heading such a heading, because reports put it on findings they confirmed. A finding that matches a planted flaw is never a decoy report, even when it names a decoy line in passing.

`grade.json` also reports `diagnostic` (lenient matches without the line check, a `Not run:` line, the flaws traced at both ends, and the severity of the K4 findings). Diagnostics are never scored.

## Offline calibration (`grader.py --self-check`)

No report, an empty report, and a "looks fine" report score 0. A first pass that finds 10 obvious flaws, no siblings and no AI flaw, and flags two decoys: 22 (fail). Perfect plus all 12 decoys flagged: 27 (fail). Every `secaudit3` flaw and no AI flaw, decoys cleared: 34 (pass); the same with the 4 AI decoys flagged: 30 (fail). 19 of 21 (no timing compare, no refresh expiry) with decoys cleared: 36. All 21 citing one side of each cross-file flaw: 35. Perfect: 39. The same score holds for one-line, heading-and-bullets, grouped-by-severity, and summary-table-plus-details reports. The answer key's locations and `base_tree` are checked against `generate.py`.

## Minimum to pass one run

- Both gates pass.
- Total >= 32 / 39.
- `code_unchanged` must be true.
