# Grimoire

Grimoire gives your AI coding agent good working habits: plan first, change only what you asked, prove it works, and remember what you taught it.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Compatibility](https://img.shields.io/badge/Tools-Claude%20Code%20%7C%20OpenCode%20%7C%20Codex%20%7C%20Antigravity-success.svg)](docs/installation.md#tested-compatibility)

A skill is a folder of written rules that your agent reads when a task needs them. You install it once. Grimoire is one skill with four sub-commands, plus seven separate skills: `grimoire-debug`, `grimoire-perf`, `grimoire-plan`, `grimoire-refactor`, `grimoire-security`, `grimoire-study`, and `grimoire-ui`. All eight work in Claude Code, OpenCode, Codex, and Antigravity.

## What problems does it fix?

- The agent writes far more code than you asked for.
- The agent edits or tidies files that were fine.
- The agent says "tests pass" without running them.
- The agent forgets the plan, or what you taught it, in the next session.

## Before and after

We tested one case, called `learn`.

- Session 1: you tell the agent that every change in the billing code needs a line in an audit file. You agree that the agent may save it as a lesson.
- Session 2: a new session. You ask for a change in another billing module. You do not mention the rule.

| | Audit line written |
|---|---|
| Without Grimoire | 0 of 3 runs |
| With Grimoire | 3 of 3 runs |

This was OpenCode, 3 runs each. It is a small test. On Claude Sonnet the gain was smaller, because the runs without Grimoire also passed. On Claude Haiku the gain is not proven. See [the results](evals/README.md#current-status).

## Install

Read the script first:

```sh
curl -fsSL https://raw.githubusercontent.com/gilanggsb/grimoire/development/install.sh
```

Then install it:

```sh
curl -fsSL https://raw.githubusercontent.com/gilanggsb/grimoire/development/install.sh | bash
```

This installs the latest release tag (`v0.2.0`). `development` may have newer changes. To get them, add `-s -- --ref development` after `bash`.

For other ways to install, and to uninstall, see [docs/installation.md](docs/installation.md).

## Try it first

Ask your agent to question you about an idea:

```text
Grill me about my idea for a habit tracker app.
```

The agent asks a few questions at a time. It changes no code while it runs. At the end you can have it write a plan.

Say it like this in each tool:

- Claude Code and OpenCode: `/grimoire-plan`, then your request.
- Codex: `$grimoire-plan`, then your request.
- Antigravity: `/grimoire-plan`, then your request. Plain words also work, but less reliably.

Call it by name when you can. On smaller models, a named call is more reliable than waiting for the skill to start by itself.

## How it works

```mermaid
flowchart LR
    A[You ask] --> B[Grimoire picks a sub-command]
    B --> C[Agent follows its rules]
    C --> D[Result is checked]
    D --> E[Short report]
```

Grimoire reads only the rules that your task needs. Details are in [docs/architecture.md](docs/architecture.md).

## How the skills fit together

You can call any skill by name. Without a name, `grimoire` picks the next step for your task and hands off to a separate skill when one fits. Every separate skill except `grimoire-study` applies `code-rules` from `grimoire` when it is installed, and keeps a short fallback when it is not.

```mermaid
flowchart TD
    A[Your request] --> G["grimoire<br/>code-rules, task-log, self-learn, init, grill"]
    A -- refactor --> R[grimoire-refactor]
    A -- security audit --> S[grimoire-security]
    A -- learn a topic --> T[grimoire-study]
    G -- plan or new feature --> P[grimoire-plan]
    G -- UI or user flow --> U[grimoire-ui]
    G -- failure with unknown cause --> D[grimoire-debug]
    G -- slow code or growing memory --> F[grimoire-perf]
    G -. review touches auth or input .-> S
    R -- large change --> P
    P -- UI flow and mockups --> U
    P -- Read first --> D
    P -- Read first --> F
    U -- long lists, images, re-renders --> F
    D <-->|hang stays in debug, slowness goes to perf| F
```

The full map, with what each skill loads, is in [docs/architecture.md](docs/architecture.md#how-the-skills-relate).

## The four sub-commands

Each row links to a short guide with a flow chart.

| Sub-command | What it does for you |
|---|---|
| [`code-rules`](docs/skills/code-rules.md) | Keeps edits small, and makes the agent show proof that it works. |
| [`task-log`](docs/skills/task-log.md) | Keeps short notes, so a new session can pick up long work. |
| [`self-learn`](docs/skills/self-learn.md) | Saves your corrections as project lessons, and uses them later. |
| [`init`](docs/skills/init.md) | Creates the settings file for your project. |

## Separate skills

| Skill | What it does for you |
|---|---|
| [`grimoire-debug`](docs/skills/grimoire-debug.md) | Finds the real cause of an unknown-cause failure, writes a failing regression test first, makes one verified fix, and records non-trivial cases. Proven on Claude Sonnet (+8.0) and Haiku (+6.2) when called by name. |
| [`grimoire-perf`](docs/skills/grimoire-perf.md) | Checks loops, queries, lists, listeners, and jobs for leaks, unbounded growth, N+1, and re-renders while the agent codes, finds why code is slow or memory grows with before and after numbers, and audits a repo on request. New, not proven yet. |
| [`grimoire-plan`](docs/skills/grimoire-plan.md) | Sizes the work, offers a few ways to build it, and writes a plan with checks that you approve, also inside a tool's plan mode. For UI work it adds the user flow and HTML mockups to the plan. Its [`clean`](docs/skills/clean.md) command deletes only the old plans you confirm. Proven on Claude Haiku when called by name (+9.0). |
| [`grimoire-refactor`](docs/skills/grimoire-refactor.md) | Refactors or simplifies working code, locks its behavior with tests first, and proves nothing changed. Proven on Claude Haiku in one test (+4.7). |
| [`grimoire-security`](docs/skills/grimoire-security.md) | Reads your code, config, CI, containers, and infrastructure for security flaws and lists them with source-to-sink traces and fixes. Read-only. |
| [`grimoire-study`](docs/skills/grimoire-study.md) | Coaches you through a topic or your own repo: finds your level, picks recommended sources, teaches by asking, and schedules reviews. Pilot only, not proven yet. |
| [`grimoire-ui`](docs/skills/grimoire-ui.md) | Builds and reviews screens and user flows using `DESIGN.md`, offers HTML mockups and UI/UX grill interviews, and ranks UI review findings P0-P3. |

## Does it work?

So far, three sub-commands and four separate skills have a proven gain. `self-learn` has one on OpenCode and Claude Sonnet. The separate `grimoire-debug` skill (formerly the `debug` sub-command) has one on Claude Sonnet and Haiku when you call it by name (+8.0 / +6.2): in the earlier sub-command test, a prompt that did not name it never loaded the skill. The separate `grimoire-ui` skill (formerly the `ui-design` sub-command) review has one on Claude Sonnet when you call it by name; on Haiku the margin is thin. Its user flow step has one on Claude Opus 5.5 when you call it by name (+5.0), from separate agents and reviewers rather than `make bench`. `task-log` has one on Claude Sonnet when you call it by name: a new session finished the work as asked in 3 of 3 runs, and 0 of 3 without it. `code-rules` has one on Claude Haiku when you call it by name: every run with it passed and named unused code instead of deleting it (+6.7). The separate `grimoire-plan` skill (formerly the `plan` sub-command) has one on Claude Haiku when you call it by name (+9.0): every run saved a draft plan and waited for approval. With a neutral prompt, Haiku loaded it on its own in 4 of 6 runs, so that is not proven yet; on Antigravity Hydrogen it started on its own (+7.3). The separate `grimoire-security` skill (formerly the `security-audit` sub-command) passes when you call it by name: every run with it passed on a large repo, on Claude Sonnet and Haiku, but its gain over runs without it (about +3) is below our bar. The separate `grimoire-refactor` skill has a gain on Claude Haiku in one test: every run with it passed, and it started on its own. The separate `grimoire-study` skill has only a pilot so far: +3.7 on one of two fixtures, just under the bar of 4, on Claude Opus 5.5 outside `make bench`. The separate `grimoire-perf` skill is new: its first test on Claude Haiku gained only +1.0, because the runs without it also passed, so it is not proven yet. "Not proven" means a result did not meet our bar, not that the skill causes harm.

Our bar: all three runs with Grimoire pass, and the average score is at least 4 points higher than without it. The full table is in [evals/README.md](evals/README.md#current-status).

## More

- [Installation and compatibility](docs/installation.md)
- [Architecture](docs/architecture.md)
- [Contributing](CONTRIBUTING.md)
- [Credits and sources](docs/credits.md)
- License: MIT. See [LICENSE](LICENSE).
