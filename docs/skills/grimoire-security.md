# grimoire-security

`grimoire-security` reads your own code, config, CI workflows, Dockerfiles, and infrastructure files and lists security flaws, each with the attack path and a fix. It only reads. It never attacks a live system and never changes code on its own.

## When to use it

Use it before a release, after a large change, or when you take over a codebase and want to know where it is weak.

Skip it if you want a penetration test of a running server, URL, or account. That needs written permission and a separate tool. Skip it too if you only want a general code review: use [code-rules](code-rules.md).

## Try it

- "Run grimoire-security on this repo."
- "Use grimoire-security on the changes in this branch."

Call it by name: `/grimoire-security` in Claude Code, OpenCode, and Antigravity, or `$grimoire-security` in Codex (or ask directly for a security audit). It does not run unasked during normal coding or diff reviews. A normal diff review that touches authentication, authorization, input handling, dependencies, or deploy config ends with a one-line offer to run it.

## How it works

```mermaid
flowchart TD
    A[You call grimoire-security] --> B[Agent sets the target:<br/>path, branch, diff, or repo]
    B --> C[Agent maps entry points,<br/>outside data, and assets]
    C --> D[Agent checks each category<br/>on the checklist]
    D --> E{Input reaches a sink<br/>with no guard?}
    E -- Yes --> K[Agent tries to disprove it]
    K -- Survives --> F[Finding with severity,<br/>then search for the same pattern]
    K -- Unsure --> G[Not confirmed list]
    E -- No --> H[Dropped]
    K -- Disproved --> H
    F --> I[Report to .grimoire/security/audit.md]
    G --> I
    I --> J[End line lists checks not run;<br/>offer to fix Critical and High]
```

## What you get

- One line per finding: `path:line | severity | CWE-ID name | problem and attack path | fix`, from Critical to Low.
- A `Not confirmed` list for candidates it could not prove, each with what would confirm it.
- An end line: `Security audit: <n> findings (<c> critical, <h> high). Not confirmed: <n>. Not run: <checks>.` It names every check it skipped, such as a dependency scan with no scanner installed.
- Secrets are shown as their first 4 characters and `…`, never in full.
- The report goes to `.grimoire/security/audit.md`, or a path you name. It is overwritten on each audit, with no history. If that folder is not git-ignored, the agent tells you once.
- When there are Critical or High findings, the reply ends with one offer to fix them.

## Checklist

Secrets, injection, file paths and uploads, unsafe deserialization (including pickle model files), server-side requests, authentication, authorization (including missing owner and role checks), session and web settings, crypto, config, containers, CI workflows (including caches and publish tokens in release jobs), infrastructure files, dependencies (including install scripts and dependency confusion), agent and auto-run files (agent settings with hooks or auto-approved tools, instruction files that tell an agent to run or install things, editor tasks, devcontainers, git hooks, hidden unicode), data in logs, and AI features (prompt injection that reaches tools or private data, unchecked model output, agents with too much access).

Not reported by default, because they are mostly noise: rate limiting, denial of service, open redirects, and missing security headers. Ask for them, or the agent reports one only with concrete impact.

## Limits

- It reads code; it does not run the app or send requests. Dynamic tests are always listed under `Not run`.
- It uses a dependency scanner only if one is already installed, and installs nothing without your yes. Otherwise it asks once per audit before it sends package names and versions to the OSV database. Advisory IDs come only from a scanner or OSV.
- To fix findings, ask for it. The agent then works under [code-rules](code-rules.md), one finding per change.
- Benchmark status: passes with-only, gain NOT PROVEN. On `secaudit3`, a repo too large to read whole (452 files, 16 planted flaws, 8 decoys, scored out of 30), every run with the skill passed when called by name: Claude Sonnet 27.7 against 24.7 without the skill (+3.0), Claude Haiku 25.3 against 22.0 (+3.3). With the skill, reports cited both ends of cross-file flaws, listed what was not run, and gave correct line numbers. The gain is below the bar of 4, so it is not proven. On the smaller tests the skill made no difference. On `secaudit` (Claude Sonnet, 3 runs each) the skill and the no-skill baseline both found all 8 flaws: 20.0 against 19.7, a gain of +0.3. The harder `secaudit2` adds CI workflows, a Dockerfile, an install script, Terraform, cross-file flaws, variants, and convincing decoys, but Sonnet without the skill still found all 13 flaws: 19.0 with the skill against 20.0 without, a gain of -1.0. A prompt that does not name the skill is not tested, because it never starts on its own. The AI checks added in 0.19.0 were tested on `secaudit4` (the large repo plus an AI assistant with 5 AI flaws): with the skill every run passed, but the gain was +2.7 on Claude Haiku and +1.3 on Claude Sonnet, and runs without the skill already found most AI flaws (4.3 of 5 on Haiku, 5 of 5 on Sonnet), so the gain is not proven. The agent, auto-run, model file, registry, and release checks added in 0.20.0 have no benchmark yet. See [the benchmark results](../../evals/README.md).

## Full rules

- [`SKILL.md`](../../skills/grimoire-security/SKILL.md): scope, steps, checklist, severity, and report.
