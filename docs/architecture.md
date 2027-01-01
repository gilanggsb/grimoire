# Architecture

## What is a skill?

A skill is a folder of plain text files that tells an AI agent how to do one kind of job. The agent first sees only a short description. It reads the full rules only when your request matches that description.

Grimoire is one skill, `grimoire`, with four sub-commands, plus seven separate skills, `grimoire-debug`, `grimoire-perf`, `grimoire-plan`, `grimoire-refactor`, `grimoire-security`, `grimoire-study`, and `grimoire-ui`. Many prompt libraries put thousands of tokens of rules into every conversation. Grimoire loads rules only when a step needs them.

## The two-tier router

```text
skills/grimoire/
├── SKILL.md        Tier 1: the router
└── references/     Tier 2: detail, read one file at a time
```

- **Tier 1 (router):** `SKILL.md` holds the front matter, the list of sub-commands, and the routing rules. It is about 0.9K tokens. The agent loads it when Grimoire is called.
- **Tier 2 (detail):** each reference file loads only when its step starts. An agent that writes code never reads `task-log-maintenance.md`. An agent that reviews a diff never reads `task-log-template.md`.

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

## How the skills relate

Each separate skill is its own folder and works alone. When another skill is installed, it names that skill and says when to use it ("if installed"). It never copies its rules. Solid arrows load or apply another skill's files; dotted arrows only hand off or offer.

```mermaid
flowchart LR
    subgraph core[grimoire]
        CR[code-rules]
        TL[task-log]
        SL[self-learn]
        GR[grill]
        IN[init]
    end
    P[grimoire-plan]
    U[grimoire-ui]
    D[grimoire-debug]
    F[grimoire-perf]
    R[grimoire-refactor]
    S[grimoire-security]
    T[grimoire-study]

    P -- applies --> CR
    P -- interviews with --> GR
    P -- tracks with --> TL
    U -- applies --> CR
    U -- interviews with --> GR
    D -- applies --> CR
    D -- tracks with --> TL
    D -- lessons to --> SL
    F -- applies --> CR
    F -- tracks with --> TL
    F -- lessons to --> SL
    R -- applies --> CR
    S -- fixes with --> CR

    CR -. large work .-> P
    CR -. unknown-cause failure .-> D
    CR -. UI diff review .-> U
    CR -- MUST 14: network call, query,<br/>loop, listener, timer, cache, job --> F
    CR -. review offers .-> S
    GR -- UI questions --> U
    P -- UI flow, mockups,<br/>Read first --> U
    P -- Read first --> D
    P -- Read first --> F
    U -- lists, images, re-renders --> F
    R -. large change .-> P
    D -. slow, no failure .-> F
    F -. hang or endless loop .-> D
```

`grimoire-study` stands alone: it names other skills only to say what it is not for. The arrow from `code-rules` to `grimoire-perf` is the only one that loads another skill's files during normal coding, and only for a change that touches one of the listed parts (code-rules MUST 14) (about 1.2K-1.5K tokens).

## Which file loads when

| Sub-command | Main file | Extra files, and the step that loads them |
|---|---|---|
| `code-rules` | `code-rules.md` | `code-rules-edge-cases.md` when you plan a task; `code-rules-review-checklist.md` when you review a diff |
| `task-log` | `task-log.md` | `task-log-template.md` when it writes the log; `task-log-maintenance.md` to create, locate, resolve a conflict, or prune |
| `self-learn` | `self-learn.md` | `self-learn-template.md` to draft or edit an entry; `self-learn-maintenance.md` for stats, list, forget, and review |
| `init` | `settings.md` | none |

All reference files are in [`skills/grimoire/references/`](../skills/grimoire/references/).

## Token cost

These numbers are rounded. A token is about 4 bytes of text.

| Task | Files loaded | About |
|---|---|---|
| Coding task | `SKILL.md` + `code-rules.md` | 2.6K tokens |
| Large planning run (`grimoire-plan`) | `SKILL.md` + `plan-tasks.md` + `plan-template.md` | 3.1K tokens |
| Large planning run with UI (`grimoire-plan` + `grimoire-ui`) | the row above + `plan-ui.md` + `flow.md` + `mockup.md` | 5.3K tokens |
| Run a saved plan (`grimoire-plan`) | `SKILL.md` + `plan-execute.md`, plus the coding-task files for code | 3.0K tokens |
| UI build (`grimoire-ui`) | `SKILL.md` + `rules.md` | 1.8K tokens |
| UI build with a user flow (`grimoire-ui`) | `SKILL.md` + `rules.md` + `flow.md` | 3.1K tokens |
| UI review (`grimoire-ui`) | `SKILL.md` + `review.md` + `rules.md` | 2.4K tokens |
| Root-cause debug (`grimoire-debug`) | `SKILL.md` | 1.7K tokens |
| Performance check while coding (`grimoire-perf`, via `code-rules`) | `general.md` + one area file, on top of the coding-task files | 1.2K-1.5K tokens |
| Performance investigation (`grimoire-perf`) | `SKILL.md` + `general.md` + `investigate.md` + one area file | 3.1K-3.2K tokens |
| Performance audit (`grimoire-perf`) | `SKILL.md` + `general.md` + `audit.md` + the area files the repo needs | 3.2K-5.2K tokens |
| Security audit (`grimoire-security`) | `SKILL.md` | 2.1K tokens |
| Study, first session (`grimoire-study`) | `SKILL.md` + `setup.md` + `sources.md` + `tutor-loop.md` | 2.2K tokens |
| Study, later session (`grimoire-study`) | `SKILL.md` + `review.md` + `tutor-loop.md` | 1.8K tokens |

For current exact sizes, run `scripts/check-skills.sh`. It prints the size of `SKILL.md`, the references, and the total.

## Limits that keep it small

`scripts/check-skills.sh` enforces these rules:

- `SKILL.md` is at most 10,000 B.
- Each file in `references/` is at most 8,000 B.
- Every reference file is routed from `SKILL.md`, and every file `SKILL.md` names exists.

The authoring rules are in [`AGENTS.md`](../AGENTS.md) and [`CONTRIBUTING.md`](../CONTRIBUTING.md).
