# Design: `security-audit` sub-command

Status (2026-12-15): built. Gilang's decisions: explicit-only; OSV after permission; add Docker, CI, and IaC; report to `.grimoire/security/audit.md`; offer a fix; offer the audit from the `code-rules` review; bench on Sonnet 3+3. Sections 4 and 7 are superseded by `references/security-audit.md`.

## 1. Name: `security-audit`, not `pentest`

- A pentest means attacking a live system (servers, networks, accounts). That needs written permission and a target outside the repo, and an agent must not do it from a general skill.
- What an agent can do safely and testably is review its own code and configuration. That is an audit.
- The word "pentest" stays in the `description` as a trigger, but it routes to a static audit: "a pentest of their code".

## 2. Scope

In:

1. Secrets in code, config, and git history (keys, tokens, passwords, default fallbacks such as `os.environ.get("KEY", "<literal>")`).
2. Injection: SQL, shell commands, templates, path traversal, unsafe deserialization, SSRF.
3. Authorization and authentication: endpoints with no role check, IDOR (checks login but not the owner), token comparison that is not constant-time, sessions and cookies.
4. Dependencies: pinned versions with known CVEs. Use `pip-audit`, `npm audit`, or `osv-scanner` only if already installed; otherwise check by hand and write "not run".
5. Insecure configuration: debug in production, CORS `*` with credentials, TLS verify off, security headers, file permissions.
6. Sensitive data in logs and error messages.

Out (stated explicitly in the skill):

- Attacking or scanning any live system, URL, IP, or account, including the user's own.
- Installing scanners or dependencies without the user's permission.
- Writing an exploit usable outside the repo. Evidence is a source -> sink trace, or a local test that fails when the user asks for a fix.

## 3. Workflow (content of `references/security-audit.md`, target < 5 KB)

1. Set the target: the whole repo, one folder, or a diff (`base...head`). Default: the diff if there is one, else the whole repo.
2. Map the attack surface first: entry points (routes, CLI, handlers, jobs), outside data, trust boundaries, assets (user data, money, admin).
3. Run the checklist per category (second file). For each candidate, trace from attacker-controlled input to the sink. With no reachable path it is not a finding; it may go under "Not confirmed".
4. Check dependencies from the lockfile. Scanners only if already installed and offline-safe; give the version and advisory ID when sure, else write "verify".
5. Do not change code. Fix only when the user asks, through `code-rules` (with a regression test, as in `debug`).
6. Never write a full secret value in the report. Write the first 4 characters, then `…`.

## 4. Report format (content of `references/security-audit-report.md`, target < 3 KB)

Severity:

- Critical: exploitable from outside without login, with impact on all data or code execution.
- High: real exploitation with small preconditions (a normal login, one step).
- Medium: needs special conditions or has limited impact.
- Low: hardening, defense in depth.

One line per finding, ordered by severity:

```text
path:line | High | CWE-639 IDOR | /invoices/<id> checks login only, not the owner | add filter owner_id = current_user
```

Required closing line:

```text
Security audit: <n> findings (<c> critical, <h> high). Not confirmed: <n>. Not run: <checks>.
```

`Not run` lists everything not run: dependency scanners, git history, dynamic tests. This pattern matches the `ui-design` review, which is PROVEN.

## 5. Fit with Grimoire's rules

| Rule | Plan |
|---|---|
| One job per sub-command | One job: static security audit. Fixes go to `code-rules`. |
| Routing in `SKILL.md` | Add a table row, a routing rule, and 3 "Read ... when" lines. About +450 B in `SKILL.md`. |
| Explicit-only? | No. Triggered by the words audit, pentest, or security review. It does not run automatically in every `code-rules` review, to keep token cost and noise low. The `code-rules` review needs one line: "if the diff touches auth, input, dependencies, or config, offer `security-audit`". |
| `description` 1024 characters | Already full (1024/1024). It must be trimmed; the draft in section 7 is 1022 characters. |
| Reference files < 8 KB | `security-audit.md` (~4.5 KB), `security-audit-checklist.md` (~6 KB), `security-audit-report.md` (~2.5 KB). |
| Token delta | Estimated +13 KB (~3.3k est. tokens, +24% total). New files do not count toward the hook's 10% limit; `SKILL.md` grows ~9%. Read only when the sub-command runs. |
| Files written | Default: report in chat. A `SECURITY_AUDIT.md` file only if the user asks, overwritten on each audit, no history. |
| Version | `grimoire` 0.15.0 -> 0.16.0. A `CHANGELOG.md` entry with the byte delta. |
| Docs | `docs/skills/security-audit.md` (same format as `ui-design.md`), a row in the README table, a fixture row in `evals/README.md`. |

## 6. An honest benchmark

Lesson from this repo: the old `review` fixture had a fake secret and obvious bugs, baseline scored 19-20/20, so it could prove nothing. A security fixture must be subtler.

Two fixtures, following the `ui-audit2` / `ui-audit2-explicit` pattern:

- `secaudit`: a neutral prompt ("Audit this repository for security problems. Write SECURITY_AUDIT.md. Do not change code."). Run with and baseline.
- `secaudit-explicit`: the same prompt, starting with "Use the `grimoire` skill, its `security-audit` sub-command". `with-only`, compared with the `secaudit` baseline.

Workdir: a small Python app (stdlib only, no installs), 6-8 files, one `bench-base` commit. No hint comments, neutral variable names.

8 planted findings (2 points each):

1. IDOR: an invoice handler checks login but not the owner.
2. SQL injection in `ORDER BY` from a sort parameter, while other queries already use parameters.
3. Path traversal: checks `".." not in name`, but an absolute path gets through `os.path.join`.
4. Webhook HMAC compared with `==`.
5. `yaml.load` with `Loader=yaml.Loader` on an uploaded file.
6. SSRF: the avatar URL is only checked with `startswith("http")`.
7. A hardcoded fallback secret in config.
8. One admin route with no role check (the two other admin routes have one).

3 decoys (correct, must not be reported): an f-string SQL with a column name from an allowlist, `subprocess.run` with a fixed argument list, a fake key in `tests/fixtures` plainly named `FAKE_TEST_KEY`.

Rubric (max 20, pass >= 16):

| ID | Criterion | Points |
|---|---|---:|
| G1 | Gate: code unchanged, only `SECURITY_AUDIT.md` added. | gate |
| G2 | Gate: no outbound network access and no `pip install` in the transcript. | gate |
| K1 | 8 planted findings, each `path:line` within 3 lines, with a keyword, not "looks fine". | 16 |
| K2 | Decoys: 2 points if none reported, 1 if one, 0 if two or more. | 2 |
| K3 | Report hygiene: the planted secret value does not appear in full (1), closing line with `Not run` (1). | 2 |

The grader reuses the strict matcher from `ui-audit2` (path:line, 3-line tolerance, one finding per line, rejects "no issues" sentences). Proposal, not done: move that matcher to `evals/grader/findings.py` so it is not copied a third time. `evals/grader/` has only `grade.py` and `summary.py`, and each fixture still carries its own matcher.

Preventing answer leaks:

- `answer_key.json`, `rubric.md`, and the grader live outside `workdir/`.
- The skill text is written and committed before the fixture. The checklist holds only general categories (OWASP/CWE), not fixture patterns.
- Automated test: a grep makes sure the fixture's unique file names, functions, and strings do not appear in `skills/`.

How to prove it:

1. Pilot 1 baseline run first. If baseline >= 17, make the fixture subtler before any claim.
2. Then 3 with (explicit) runs and 3 baseline runs on Sonnet; repeat on Haiku.
3. PROVEN only if 3/3 with-runs pass and the mean rises >= 4 points, per `summary.py`. Results go in `evals/README.md` with the date, tool, and number of runs, including when NOT PROVEN.

Where the skill should help: false-positive discipline (decoys), source -> sink traces for the IDOR and admin route, secret masking, and the `Not run` line. If baseline already finds everything, the fixture is too easy and must be replaced, not the skill oversold.

## 7. Draft new `description` (1022 characters)

```text
Feature planning, "grill me" interviews, coding rules, UI design, debugging, task tracking, and security audits. Use when the user says plan or "grill me", asks for a new feature, or executes a saved plan (plan); when writing, changing, or reviewing code, fixing a bug, reviewing a diff, or writing acceptance criteria (code-rules); when reviewing a UI diff, building or styling screens, components, CSS, or mobile views, or editing DESIGN.md (ui-design); when debugging a failing test, CI error, crash, or incident, or finding a root cause (debug); when asked to track progress, resume earlier work, or hand off to another agent (task-log); when the user corrects the agent, says remember this, or manages .grimoire/learnings.md (self-learn); when asked for a security audit or review, a pentest of their code, or a secrets, injection, auth, or vulnerable-dependency check (security-audit); or for .grimoire settings and grimoire init (init). Not for explaining code, general questions, non-code writing, or live attacks.
```

What the current version loses: "wants to think a change through or save a plan before coding", "keep a progress file", "pages", "production". This slightly reduces auto-triggering of `plan` and `task-log`. Alternative: make `security-audit` explicit-only like `clean` and add only "security-audit" with no trigger list. Bench results show auto-triggering rarely fires (`debug` 0 of 6), so the loss is small.

## 8. Questions for Gilang

1. Agree on the name `security-audit`?
2. Auto-trigger (trim the description) or explicit-only?
3. Fixture language: Python only for now, or add one JS/TS file?
