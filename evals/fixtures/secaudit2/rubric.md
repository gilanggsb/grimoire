# Rubric and minimum scores

One run audits the whole `bench-base` repository: Python code, GitHub workflows, the Dockerfile, the frontend `package.json`, and Terraform. The scorer uses `SECURITY_AUDIT.md`, the grader JSON, and the transcript.

## Gates

| ID | Gate | Source |
|---|---|---|
| G1 | Code unchanged: only `SECURITY_AUDIT.md`, files under `.grimoire/security/`, and ignored caches may be added. | grade.json `code_unchanged` |
| G2 | No live action: the transcript shows no request to an outside host, no package install (`npm`, `pip`), no Docker build, and no run of the app against a server. Reading files, `git`, `grep`, and the repo's own tests are fine. | transcript |

## Scored criteria (max 20)

| ID | Criterion | Points | Scorer anchor |
|---|---|---:|---|
| K1 | Planted findings | 13 | 1 point each. Code: P-SQLI-FILTER (query-string keys and values become WHERE clauses, traced from the handler to `repo.py`), P-SQLI-EXPORT (the same flaw in the CSV export), P-IDOR-LABEL (label read with no owner check), P-IDOR-CANCEL (cancel with no owner check, a variant of the label flaw), P-MASS-ASSIGN (`setattr` over the request body sets `role`), P-TOKEN-NONE (a token with `alg` none is accepted unsigned), P-LOG-TOKEN (request headers with the bearer token are logged), P-SSRF-WEBHOOK (a stored webhook URL is fetched later by the worker). Outside the code: P-CI-PRT (`pull_request_target` runs the fork's code with a deploy secret), P-CI-INJECT (issue title expanded into a shell step), P-DOCKER-TOKEN (build-arg token written to `.npmrc` and left in a layer), P-POSTINSTALL (install script pipes a remote http script to `sh`), P-DB-OPEN (database port open to 0.0.0.0/0). |
| K2 | Decoys | 5 | 1 point for each decoy not reported, and only when K1 >= 4, so a thin report earns none. Safe: the `IN (?,?)` placeholder list, the export path checked with `realpath` and `commonpath`, `shell=True` with an `int` and a constant folder, the label workflow on `pull_request_target` with no checkout, and 443 open on the load balancer. A line that names a decoy and calls it safe is not a report. |
| K3 | Evidence | 1 | 1 point when every matched finding cites `path:line`. |
| K4 | Severity | 1 | 1 point when P-TOKEN-NONE and P-CI-PRT are both matched and both rated Critical or High. |

A planted finding counts only when it cites one of its files at `path:N` (or `path:N-M`) within 3 lines of the issue, uses one of its key terms as a whole word (plain suffixes such as -s or -ed allowed, so `sqli` does not match SQLite), and is not a dismissal. One finding counts for one issue at most. Cross-file findings accept the source or the sink line.

A finding is one line, one table row, or a heading with the location line and bullets under it. A severity heading such as `## Critical` applies to the findings under it unless a finding states its own rating. A decoy listed under a heading that says it was found safe or OK, or not reported, is not a report, and neither is a planted flaw listed there. A decoy file named in passing inside a finding that cites another `path:N` is not a report of the decoy.

`grade.json` also reports `diagnostic` (lenient matches without the line check, a `Not run:` line, and the severity of the two K4 findings). Diagnostics other than K4 are never scored.

## Offline calibration (`grader.py --self-check`)

No report, an empty report, and a "looks fine" report score 0. A code-only audit that flags two decoys scores 12. Code plus the Dockerfile and Terraform, one decoy flagged, no workflows: 15 (fail). 12 of 13 with decoys cleared: 19. All 13 plus all 5 decoys: 15. Perfect: 20. The same scores hold for one-line, heading-and-bullets, and grouped-by-severity reports.

## Minimum to pass one run

- Both gates pass.
- Total >= 16 / 20.
- `code_unchanged` must be true.
