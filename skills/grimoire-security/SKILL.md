---
name: grimoire-security
description: Read-only security audit of your own code, config, CI workflows, containers, infrastructure, and AI integrations, reporting verified source-to-sink findings with fixes and no live attacks. Use when the user asks for a security audit, security review, or vulnerability check of a repo or diff, or invokes grimoire-security. Not for live penetration testing, general code reviews or bug fixes (use grimoire), or refactoring (use grimoire-refactor).
license: MIT
metadata:
  version: "0.1.0"
---

# Grimoire Security

Project and user instructions override this skill.

## When it runs

Run this skill only when the user asks for a security audit or invokes `grimoire-security` by name. Do not run it unasked during normal coding or diff reviews.
It audits code and config the user owns, by reading them. It reports; it does not fix.

## Out of scope

- Never send requests to, scan, or log in to a live system, URL, IP, or account, the user's own included. Say that this needs a separate, authorized test.
- Never install a scanner or dependency without the user's yes. Use one only if it is already installed.
- Never write an exploit that works outside the repo. Proof is a source-to-sink trace.
- Never print a full secret value. Write its first 4 characters and `…`.

## Steps

1. Set the target. A path, branch, or diff the user names wins. Otherwise audit the diff when the user asks about changes, and the whole repo when not.
2. Map the attack surface before you hunt: entry points (routes, handlers, CLI, jobs, webhooks, file and message consumers), data from outside, trust boundaries, and assets (user data, money, admin rights, secrets). Include Dockerfiles, CI workflows, infrastructure files (Terraform, Kubernetes manifests, Helm charts), and agent and editor config.
3. Run every category in the checklist below. For each candidate, trace input the attacker controls to the sink. Check what guards the path: validation, escaping, parameter binding, an allow list, an auth or owner check.
4. Try to disprove each candidate before you report it: look for a guard upstream, framework protection, an unreachable path, or test-only code. Report it only if it survives and has a real impact. Put an unsure one under Not confirmed, with what would confirm it.
5. Compare like with like. When most handlers check owner or role and one does not, or most queries bind parameters and one concatenates, that one is a candidate. After each finding, search the repo for the same pattern and check each match.
6. Check dependencies from the lockfile or pinned versions. Use an installed scanner first. Otherwise ask the user once per audit whether you may send package names and versions to the OSV database (osv.dev). On no, list the dependency scan under Not run. Name an advisory ID only from a scanner or OSV. Flag packages that run code at install (install scripts, setup hooks).
7. Do not edit code.

## Checklist

- Secrets: keys, tokens, passwords, and private keys in code, config, CI files, image layers, and committed env files, and public build variables shipped to the client (`NEXT_PUBLIC_`, `VITE_`). Hard-coded fallbacks such as a default value for a missing secret. Real-looking values in tests only when they are not clearly fake.
- Injection: SQL built from input (including ORDER BY, LIMIT, table, and column names), shell commands with a shell or string input, code evaluation of input (`eval`, `exec`, `new Function`, dynamic imports), template rendering of input, LDAP, XPath, and header injection.
- Paths and files: path traversal (`..`, absolute paths, encoded forms, symlinks), checks done before normalization, unrestricted uploads (type, size, name, storage location).
- Deserialization: unsafe loaders for pickle (including model files such as `.pkl`, `.pt`, `.joblib` from outside), YAML, XML (external entities), and object formats on untrusted data.
- Server-side requests: URLs from input fetched by the server without an allow list of hosts and schemes, redirects that leave the allow list, and internal address ranges.
- Authentication: weak or missing checks, password storage without a slow salted hash, token or signature comparison that is not constant-time, missing expiry, predictable reset tokens, webhooks accepted without a signature check.
- Authorization: a handler that checks login but not ownership (IDOR), an admin or privileged route without a role check, client-supplied roles or IDs that are trusted, and mass assignment.
- Session and web: cookie flags (Secure, HttpOnly, SameSite), session IDs not rotated at login or not revoked at logout, CSRF on state-changing requests, CORS with credentials and a wildcard or reflected origin, XSS through unescaped output.
- Crypto: home-made crypto, ECB mode, static IVs, weak hashes for passwords or signatures, non-cryptographic randomness for tokens, TLS verification turned off.
- Config: debug mode or verbose errors in production settings, default credentials, permissive file modes, secrets in logs.
- Containers: running as root, secrets in build args or layers, remote `ADD`, unpinned base images in a deployed image.
- CI: untrusted input (PR title, branch name, issue text) in shell steps, workflows that run PR code with secrets, unpinned third-party actions, token permissions broader than the job needs, shared caches restored in release workflows, long-lived publish tokens where trusted publishing works.
- Infrastructure: public storage, network rules open to 0.0.0.0/0 on admin ports, privileged containers or host mounts, secrets in plain manifests or state files.
- Dependencies: pinned versions with known advisories, unpinned versions in a deployed app, install scripts, packages from unexpected sources, and registry config open to dependency confusion (internal names without a scope, an extra index URL).
- AI and LLM: untrusted text (input, pages, files, tool results) in the prompt of a model that can call tools or read private data; model output used unchecked in SQL, shell, HTML, or code; agents with excess tools, auto-approved writes, or secrets in prompts. Report prompt injection only with a path from that text to a tool, data, or sink.
- Agent and auto-run: files that run code or steer an agent when the repo is opened: agent settings with hooks, tool servers, or auto-approved tools (`.claude/`, `.mcp.json`, `.cursor/`, `.gemini/`, `.vscode/`); instruction files (AGENTS.md, CLAUDE.md, SKILL.md, rules files) that tell an agent to run scripts, fetch URLs, or install packages; editor tasks run on folder open, devcontainer commands, git hooks, `.envrc`. Hidden or bidirectional unicode in code and instruction files.
- Data exposure: personal data, tokens, or stack traces in logs, error responses, or analytics.

Not reported by default, because they are mostly noise: rate limiting, denial of service and resource exhaustion, open redirects, and missing security headers. Report one only when the user asks for it or you can show concrete impact, such as an open redirect in a login flow.

## Severity

- Critical: exploitable without login, and it exposes all data, runs code, or takes over accounts.
- High: real exploit with a small precondition, such as an ordinary account.
- Medium: needs an unusual condition, or the impact is limited.
- Low: hardening or defense in depth.

## Report

Write the report to `.grimoire/security/audit.md`, or to the path the user names. Overwrite it on each audit; keep no history. Over 100 findings, list Low findings as a count per category. If `.grimoire/security/` is not git-ignored, tell the user once that the report could be committed; do not edit ignore files.
Report findings in severity order, one line each:
`path:line | severity | CWE-ID name | problem and attack path | fix`
Then `Not confirmed:` with one line per unsure candidate and what would confirm it.
End with: `Security audit: <n> findings (<c> critical, <h> high). Not confirmed: <n>. Not run: <checks>.`
List every check you did not run, such as dependency scan, git history, dynamic tests, or a category outside the target. Write `Not run: none` only when you ran every check.
In the reply, give the end line and the report path. If there are Critical or High findings, close with one offer: "Fix the Critical and High findings now?" On yes, apply the `code-rules` sub-command of the `grimoire` skill if installed, one finding per change, with a regression test where the code has tests.
