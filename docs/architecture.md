# Architecture

## What is a skill?

A skill is a folder of plain text files that tells an AI agent how to do one kind of job. The agent first sees only a short description. It reads the full rules only when your request matches that description.

Grimoire is one skill, `grimoire`, with nine sub-commands, plus two separate skills, `grimoire-refactor` and `grimoire-study`. Many prompt libraries put thousands of tokens of rules into every conversation. Grimoire loads rules only when a step needs them.

## The two-tier router

```text
skills/grimoire/
├── SKILL.md        Tier 1: the router
└── references/     Tier 2: detail, read one file at a time
```

- **Tier 1 (router):** `SKILL.md` holds the front matter, the list of sub-commands, and the routing rules. It is about 1.2K tokens. The agent loads it when Grimoire is called.
- **Tier 2 (detail):** each reference file loads only when its step starts. An agent that writes code never reads `task-log-maintenance.md`. An agent that reviews a diff never reads `plan-template.md`.

```mermaid
flowchart TD
    A[Your request] --> B[Agent reads the short description]
    B --> C{Matches Grimoire?}
    C -- No --> D[Skill stays unloaded]
    C -- Yes --> E[Load SKILL.md, the router]
    E --> F{Which sub-command?}
    F --> G[Load that command's main file]
    G --> H{Special step?}
    H -- Yes --> I[Load one more reference file]
    H -- No --> J[Work and report]
    I --> J
```

## Which file loads when

| Sub-command | Main file | Extra files, and the step that loads them |
|---|---|---|
| `code-rules` | `code-rules.md` | `code-rules-edge-cases.md` when you plan a task; `test-strategy.md` when you pick tests at a database, client, UI, or performance-budget boundary; `code-rules-review-checklist.md` when you review a diff |
| `debug` | `debug.md` | none |
| `plan` | `plan.md` | `plan-template.md` when it writes a plan file; `plan-execute.md` when it runs a saved plan; `grill.md` in grill mode |
| `task-log` | `task-log.md` | `task-log-template.md` when it writes the log; `task-log-maintenance.md` to create, locate, resolve a conflict, or prune |
| `self-learn` | `self-learn.md` | `self-learn-template.md` to draft or edit an entry; `self-learn-maintenance.md` for stats, list, forget, and review |
| `ui-design` | `ui-design.md` | `ui-design-rules.md` to build or review; `ui-design-review.md` to review; `ui-design-template.md` to write `DESIGN.md`; `ui-design-flow.md` for 2 or more screens or a flow request; `grill.md` in grill mode |
| `init` | `settings.md` | none |
| `clean` | `plan.md` (shared) | none; runs only on an explicit call |
| `security-audit` | `security-audit.md` | none; runs only on an explicit call |

All reference files are in [`skills/grimoire/references/`](../skills/grimoire/references/).

## Token cost

These numbers are rounded. A token is about 4 bytes of text.

| Task | Files loaded | About |
|---|---|---|
| Coding task | `SKILL.md` + `code-rules.md` | 2.8K tokens |
| Large planning run | `SKILL.md` + `plan.md` + `plan-template.md` | 3.4K tokens |
| Run a saved plan | `SKILL.md` + `plan-execute.md` | 2.2K tokens |
| UI build | `SKILL.md` + `ui-design.md` + `ui-design-rules.md` | 2.6K tokens |
| UI build with a user flow | `SKILL.md` + `ui-design.md` + `ui-design-rules.md` + `ui-design-flow.md` | 4.0K tokens |
| UI review | `SKILL.md` + `ui-design-review.md` + `ui-design-rules.md` | 2.6K tokens |
| Security audit | `SKILL.md` + `security-audit.md` | 2.9K tokens |
| Study, first session (`grimoire-study`) | `SKILL.md` + `setup.md` + `sources.md` + `tutor-loop.md` | 2.2K tokens |
| Study, later session (`grimoire-study`) | `SKILL.md` + `review.md` + `tutor-loop.md` | 1.8K tokens |

For current exact sizes, run `scripts/check-skills.sh`. It prints the size of `SKILL.md`, the references, and the total.

## Limits that keep it small

`scripts/check-skills.sh` enforces these rules:

- `SKILL.md` is at most 10,000 B.
- Each file in `references/` is at most 8,000 B.
- Every reference file is routed from `SKILL.md`, and every file `SKILL.md` names exists.

The authoring rules are in [`AGENTS.md`](../AGENTS.md) and [`CONTRIBUTING.md`](../CONTRIBUTING.md).
