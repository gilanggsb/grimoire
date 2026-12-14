# Grimoire

> **Shared, token-disciplined agent skills for OpenCode, Claude Code, Codex, and Antigravity.**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Compatibility](https://img.shields.io/badge/Tools-Claude%20Code%20%7C%20OpenCode%20%7C%20Codex%20%7C%20Antigravity-success.svg)](#tested-compatibility-matrix)
[![Token Architecture](https://img.shields.io/badge/Token%20Footprint-Lazy--Loaded%20Router-orange.svg)](#proof-of-token-efficiency-the-lazy-router-architecture)

Grimoire equips AI coding agents with strict software engineering discipline, cognitive safeguards against common LLM pitfalls, and bounded cross-session state tracking. One single skill directory, linked into any tool, loaded only when relevant.

---

## Why Grimoire?

When AI agents work on production codebases, they frequently stumble into well-known behavioral traps:

1. **Speculative Over-Engineering:** Writing 200 lines of abstract interfaces, unrequested configurability, or defensive handlers for impossible edge cases.
2. **Collateral Damage (Un-surgical Edits):** Silently refactoring unbroken adjacent functions, reformatting untouched lines, or deleting unrelated dead code.
3. **Hallucinated Success:** Claiming tests passed or checks succeeded without actually executing commands or inspecting output.
4. **Context Amnesia Across Sessions:** Forgetting the active plan, past decisions, or blockers when a multi-step task spans multiple sessions or agent hand-offs.

**Grimoire solves this by combining rigorous software engineering contracts with [Andrej Karpathy's LLM coding safeguards](https://x.com/karpathy/status/2015883857489522876)** into a lean, lazy-loaded skill router.

---

## Skills & Capabilities

Grimoire is structured as one unified umbrella skill (`grimoire`) offering eight focused sub-commands:

| Sub-command | Purpose | Primary Target | Loaded Reference |
|---|---|---|---|
| [`code-rules`](#1-code-rules-engineering-discipline--karpathy-safeguards) | Surgical coding standards, verification loops, edge-case coverage, and review checklists. | Runtime code & diffs | [`references/code-rules.md`](skills/grimoire/references/code-rules.md) |
| [`task-log`](#2-task-log-stateful-progress--cross-session-resume) | Bounded, stateful progress tracking for multi-step tasks without root clutter. | `.grimoire/progress.md` | [`references/task-log.md`](skills/grimoire/references/task-log.md) |
| [`self-learn`](#3-self-learn-project-lessons) | Project lessons from corrections, applied by scope in later tasks. | `.grimoire/learnings.md` | [`references/self-learn.md`](skills/grimoire/references/self-learn.md) |
| [`init`](#4-init-per-project-configuration) | Scaffolds per-project settings and git policies. | `.grimoire/grimoire-settings.json` | [`references/settings.md`](skills/grimoire/references/settings.md) |
| [`debug`](#5-debug-root-cause-debugging) | Root-cause debugging: evidence, reproduce, one-change hypotheses, one verified fix, bug case files. | `.grimoire/debug/` | [`references/debug.md`](skills/grimoire/references/debug.md) |
| [`plan`](#6-plan-proportional-verifiable-plans) | Sizes the work, compares approaches, and writes verifiable tasks; executes saved plans. | `.grimoire/plans/` | [`references/plan.md`](skills/grimoire/references/plan.md) |
| [`ui-design`](#8-ui-design-design-source-ui-rules-and-ui-review) | Finds or writes `DESIGN.md`, builds UI by shared a11y and visual rules, and reviews UI diffs (P0-P3). | `DESIGN.md` (project root) | [`references/ui-design.md`](skills/grimoire/references/ui-design.md) |
| [`clean`](#7-clean-delete-old-plans) | Lists plans and deletes only after confirmation (explicit-only). | `.grimoire/plans/` | [`references/plan.md`](skills/grimoire/references/plan.md) |

---

### 1. `code-rules`: Engineering Discipline & Karpathy Safeguards

`code-rules` enforces strict behavioral and architectural rules when writing, planning, or reviewing code:

#### Clear Agent Roles
- **Planner:** Surfaces assumptions explicitly; presents alternative readings instead of guessing silently; pushes back against over-complicated requests; plans multi-step work in verifiable units: `1. [Step] -> verify: [check]`.
- **Implementer:** Executes strictly to acceptance criteria; never introduces speculative abstractions; reports concrete command evidence.
- **Coordinator:** Runs project linting, formatting, and type-checks before submitting work.
- **Reviewer:** Enforces MUST rules and runs concrete checklist evaluations.

#### Core MUST Rules
- **Surgical Scope:** Implement acceptance criteria only. Every modified line must trace directly to the request. No adjacent refactoring, formatting changes, or cleanups. Clean up newly orphaned code created by your change; report pre-existing dead code in the summary without deleting it.
- **Verifiable Goals:** Changed behavior requires deterministic tests. Bug fixes require a reproducing test that fails before the fix. Refactoring requires tests passing before and after. Input changes require invalid input tests.
- **Evidence Over Assertions:** Never claim a check passed without printing command output. Retry until the goal is verified, at most 3 attempts; then stop and ask the user.
- **Readability:** Each function or component has one job, nesting stays about 3 levels, and size follows project lint limits (else about 50 lines per function, 300 per file). Repeated UI becomes one shared component.

The rules open with one line: bias toward caution over speed; for trivial tasks, use judgment.

#### Core SHOULD Rules (Simplicity First)
- **Anti-Speculative Abstraction:** No premature configurability, no "future flexibility" hooks, no abstractions for single-use code, and no defensive error handling for impossible states.
- **The Senior Test:** If an agent writes 200 lines that could be written in 50 plain lines, or if a senior engineer would call it overcomplicated, rewrite to simplify.

#### Modular Routed Checklists
- **Edge-Case Checklist (`references/code-rules-edge-cases.md`):** Loaded only during task planning. Categorizes risks across Input, Limits, Repetition, Failure, Concurrency, and Environment.
- **Review Checklist (`references/code-rules-review-checklist.md`):** Loaded only during diff reviews. Contains the **Junior test** ("Can a junior touch this safely without asking?") and the **Senior test** ("Is this overcomplicated?").

---

### 2. `task-log`: Stateful Progress & Cross-Session Resume

Long tasks often fail when an agent's context window resets or when work is handed off to another agent. `task-log` maintains project-level memory without cluttering your repository.

- **Zero Root Clutter:** Stored exclusively in `.grimoire/progress.md` inside your project's hidden `.grimoire/` directory. If an older root `./PROGRESS.md` is detected, it is automatically migrated.
- **Strict Token Budgeting:**
  - Active log is capped at 10 lines max; older log lines are automatically summarized into a single line.
  - Completed tasks (`## Done:`) are capped (default: 5); older completed tasks are automatically condensed into one-line entries under `## Archived`.
  - Log entries are recorded only at milestone boundaries (step finished, blocker hit, decision made), never after every trivial command.
- **One place for task status:** With a plan file, `.grimoire/progress.md` holds only `Plan` and `Next` lines plus decisions, blockers, and the log. Tasks are ticked in the plan. Without a plan file, the steps stay in `.grimoire/progress.md`.
- **Conflict Resolution Protocol:** If an agent wakes up to an active task in `.grimoire/progress.md` that does not match the user's new request, it never overwrites silently. It pauses and asks: `(a) archive`, `(b) continue`, or `(c) replace`.
- **Git Tracking Toggle:** Configurable via header (`git: true/false`). When `git: false` is configured, Grimoire automatically adds `.grimoire/progress.md` to `.gitignore`.

---

### 3. `self-learn`: Project Lessons

`self-learn` turns user corrections into short project lessons in `.grimoire/learnings.md` (committed) and applies them by scope in later tasks.

- **Capture:** watches for corrections, "remember this", repeated review rejections, and a failed command followed by a working approach. A lesson must be project-specific, recurring, and not guessable from the code.
- **Batch, don't interrupt:** at most 3 candidates at the end of a task, saved only after a yes. Secrets and personal data are never written.
- **Recall:** at the start of a code task, reads the file and applies only entries whose `scope` matches. Use counts live in the git-ignored `.grimoire/learnings-stats.md`.
- **Commands:** `add`, `list`, `forget <ID>`, `review` (prune and promote).

### 4. `init`: Per-Project Configuration

Initializes per-project settings in `.grimoire/grimoire-settings.json`.

```json
{
  "grimoire": {
    "version": "0.1.0"
  },
  "skills": {
    "task-log": {
      "git": true,
      "max-completed": 5,
      "prune-to": "summary"
    }
  }
}
```

`grimoire.version` is the settings schema version, not the skill version. Only the `task-log` keys are configurable; all other limits are fixed.

Run it via CLI with `./install.sh --init [path]` (default `.`) or conversationally (`/grimoire init` in Claude Code/OpenCode; `$grimoire init` in Codex). If the settings file already exists, it is printed unchanged.

### 5. `debug`: Root-Cause Debugging

`debug` is for a failure with an unknown cause. A small fix with a known cause stays in `code-rules`.

- **Evidence first:** read the exact error, trace, and recent changes before any edit; grep past case files for the same signature.
- **Reproduce, then fix:** a smallest failing test first, one change per hypothesis, one verified fix for the root cause. Tests are never weakened or skipped. It stops after 3 failed fixes and reports.
- **Report:** Symptom, Reproduce, Cause, Fix, Evidence, Impact (production only), and Files (case file only).
- **Case files:** `.grimoire/debug/YYYY-MM-DD-<slug>.md`, at most 15 lines, at most 20 kept, written by the agent that reports.

### 6. `plan`: Proportional, Verifiable Plans

`plan` turns a request into tasks an implementer can verify one by one, without the ceremony of full spec frameworks.

- **Proportional sizing:** Trivial (no plan), Small (inline plan; a short plan file when you call `plan` yourself), Large (plan file), Split (one plan per phase; only the current phase is detailed, later phases stay one line each).
- **Look before you ask:** reads the repo and `.grimoire/progress.md` first, asks only questions that change the plan, and states every assumed default. If the user cannot be reached, critical or hard-to-reverse decisions (a dirty working tree included) wait for approval; otherwise it decides after weighing all aspects and records the reason.
- **Approaches first:** 2-3 options with one-line trade-offs and a recommendation, picked before the plan is written. If the user is unreachable, the agent picks one and records why.
- **Grill mode (`references/grill.md`):** offered once when 2 or more open decisions could change the plan, or started with "grill me". The agent checks facts first, then sends up to 3 independent questions per message, each with a recommendation, and asks about effects instead of technology. It stops when nothing open can change the plan or you say "enough". High-risk decisions nobody could settle go on the plan's `Open` line and block their task.
- **Decisions, not code:** each task has a stable ID (T1, never renumbered), a `[ ]` / `[x]` / `[!]` mark, `Waits on` dependencies, files, interface, test, edge cases (or `none: <reason>`), and a `verify: command -> expected result` check. No function bodies. Tasks run one at a time unless `Waits on` is empty, no file is shared, and the user allows several agents.
- **Security when it matters:** if the change creates or alters a path for auth, sessions, tokens, money, uploads, permissions, crypto, trust-boundary input or an outside integration, the plan names up to 3 risks, each tied to the task and test that covers it, researched from the repo first and at most one web search round, with project names, paths, hosts and credentials kept out of queries.
- **File first:** the plan is saved as `status: draft` and its path shown before approval. No code edit happens before that.
- **Self-review:** coverage, one decision per task, consistent names, risks tested, a dependency check (every `Waits on` ID exists, no cycles), and a proportion check against plan bloat.
- **Execution:** asks for approval and the worktree choice in one question (approval also covers the local commits named in the plan's `Commits` line, never a push or merge), uses one branch per plan by default (`git switch -c <Branch>`, named `<type>/<slug>`), never one per task, ticks each task in the plan file only, and makes one commit per task with that task's files plus the plan and progress files as `T<n>: <summary>` (never pushes or merges), stops with `status: blocked` when no task is runnable, has an Abort path that leaves branches, commits and worktrees untouched, runs a test-first loop (the test fails, then passes), keeps going between tasks with recorded rulings (`Ruling: what - why - cost if wrong`), explicit re-plan triggers, a learn step at finish (a test first, else one proposed line for the project's agent instructions), and `task-log` integration by plan path: `.grimoire/progress.md` holds `Plan` and `Next` lines, not a copy of the tasks. On resume the agent lists task headings and reads only the plan header and the next task. The final report lists commands run with results, `Not run` items with reasons, and decisions made alone with reasons.
- **Bounded files and date-based IDs:** plans live in `.grimoire/plans/` with IDs and filenames in the form `YYYYMMDD-NN-<slug>` / `YYYYMMDD-NN-<slug>.md` (NN = same-day count + 1), carry Created and Updated times (Updated changes on every plan change), stay under ~150 lines, and at most 5 `done` plans are kept. A plan carries one of `draft`, `approved`, `in-progress`, `blocked`, `done` or `abandoned` (only the user's word sets `abandoned`), plus `Security` and `Previous/Next phase` fields, and may hold no secrets.

#### Plan flow

```mermaid
flowchart TD
    A[Request] --> R{Active task in<br/>progress.md?}
    R -- No --> S{Work size?}
    S -- Trivial --> X[Do it, no plan]
    S -- "Small, plan not called" --> Y["Inline list: step -> verify"]
    S -- "Small, plan called" --> W1[Write a short plan]
    S -- Large or Split --> W2[Pick an approach,<br/>write the full plan]
    W1 --> F[Save .grimoire/plans/ID-slug.md<br/>status: draft]
    W2 --> F
    F --> G[Show path and summary]
    G --> H{User approves?}
    H -- Change it --> F
    H -- Yes --> I[status: approved<br/>progress.md: Plan + Next]
    I --> B[Create branch<br/>status: in-progress]

    R -- "Yes, with a Plan line" --> P[List task headings,<br/>read the plan header]
    P --> Q{Plan status?}
    Q -- draft --> G
    Q -- approved --> B
    Q -- in-progress --> L

    B --> L{Runnable open task?}
    L -- Yes --> T[Read that task only]
    T --> U[Test first, implement, verify]
    U --> V{Verify passes?}
    V -- "No, under 3 tries" --> U
    V -- "No, 3 tries" --> Z[Re-plan affected tasks]
    Z --> F
    V -- Yes --> C["Mark [x] in the plan,<br/>one commit per task"]
    C --> L
    L -- All done --> D[Full checks and review<br/>status: done]
    L -- Tasks wait on each other --> K[status: blocked,<br/>ask the user]
```

The chart leaves out two cases: an active task that does not match the request (the agent asks first), and a small re-plan (shown to you, no new approval needed).

Loaded cost: `plan.md` 6,379 B (~1,594 tokens); `plan-template.md` 2,003 B (~500 tokens) only when writing a plan file; `plan-execute.md` 3,750 B (~937 tokens) only when executing one; `grill.md` 3,057 B (~764 tokens) only when grill mode runs.

### 7. `clean`: Delete Old Plans

`clean` runs only when you invoke it. It lists each plan in `.grimoire/plans/` with path, status, and title, asks which to delete, and deletes only confirmed files. Each deletion is logged in `.grimoire/progress.md`. It shares `references/plan.md` with `plan`.

### 8. `ui-design`: Design Source, UI Rules, and UI Review

`ui-design` runs when an agent builds, styles, or reviews UI (web and generic mobile). Project and user instructions, the project design system, and `DESIGN.md` always win over its defaults.

- **Build mode:** the agent first looks for `DESIGN.md` at the project root and for token sources (theme config, CSS variables, token files). If none exists, it asks what the product is and who it serves, checks current style trends when it has web search (generic terms only, never project details), offers three style options with one recommendation and its reason, and writes `DESIGN.md` after the user picks. If it cannot ask the user, it stops with NEEDS_CLARIFICATION.
- **Grill mode (`references/grill.md`):** shared with `plan`. For UI it covers audience, content extremes, states, small screens, accessibility, and what must not change. It never re-asks what `DESIGN.md` settles, and review mode does not use it.
- **Rules (`references/ui-design-rules.md`):** type, spacing, color, and motion; states (loading, empty, error); forms, focus, keyboard, and WCAG AA contrast; generic mobile (touch targets, safe areas, 16 px inputs); and anti-generic patterns, used only when the project has no design system.
- **Review mode (`references/ui-design-review.md`):** P0-P3 findings as `path:line | severity | problem | fix`, no scores. `code-rules` review runs it when a diff changes UI files.
- **`DESIGN.md` (`references/ui-design-template.md`):** fixed sections (Product, Audience, Style, Tokens, Component rules, Don'ts), about 4 KB max, updated in place.

---

## Proof & Verification

### Behavior benchmark

The multi-fixture benchmark covers coding rules, planning and resume, task hand-offs, self-learn lessons (`learn` fixture), debugging (`rates`), spec review (`spec-review`), project initialization, and diff review, and UI review (`ui-audit`, `ui-audit2`). See [`evals/README.md`](evals/README.md) for fixtures, conventions, commands, full results, and cost guidance.

Current status (USEFUL = every with-skill run passes and the gain over baseline is at least 4 points):

| Sub-command | Fixture | Result | Verdict |
|---|---|---|---|
| `self-learn` | `learn` | OpenCode +7.7 (3/3 pass); Claude Sonnet +4.7 (3/3); Claude Haiku +2.3 (1/3) | USEFUL on OpenCode and Sonnet; not on Haiku |
| `debug` | `rates` | OpenCode +4.7, with 2/3 pass | NOT PROVEN |
| `code-rules` | `pricing` | Claude Haiku +4.3, with 2/3 pass | NOT PROVEN |
| `code-rules` review | `review`, `spec-review` | no proven gain | NOT PROVEN |
| `task-log` | `handoff` v2 | pilot only | NOT PROVEN |
| `plan` | `orders`, `lifecycle` | no gain on `lifecycle` (saturated) | NOT PROVEN |
| `ui-design` review | `ui-audit` | OpenCode +2.7 (1/3 pass); Claude Haiku +0.3 (3/3) | NOT PROVEN |
| `ui-design` review | `ui-audit2` (subtler, neutral prompt) | OpenCode +7.7 (2/3 pass); Claude Haiku -0.3 (0/3; skill not invoked) on 0.13.1, +3.0 (0/3; skill invoked 3/3) on 0.13.2 | NOT PROVEN |

The other sub-commands (`init`, `clean`) have no gain bench. A NOT PROVEN verdict means no measured gain, not a measured harm.

### Proof of Token Efficiency: The Lazy Router Architecture

Most prompt libraries dump 4,000 to 10,000 tokens of rules into every conversation turn. Grimoire uses a **two-tier router model**:

```text
┌──────────────────────────────────────────────────────────────┐
│ Tier 1: Router (skills/grimoire/SKILL.md)                    │
│ 4,849 bytes (~1,212 tokens) - loaded on invocation only      │
└──────────────────────────────────────────────────────────────┘
                   │ (routes on demand)
                   ▼
Each command reads its own file, plus sub-references only at their step:
  code-rules ─┬─ code-rules.md                   4.7 KB
              ├─ code-rules-edge-cases.md        0.9 KB  plan step only
              └─ code-rules-review-checklist.md  1.4 KB  review only
  debug      ───  debug.md                       4.1 KB
  plan       ─┬─ plan.md                         6.4 KB
              ├─ plan-template.md                2.0 KB  write plan
              ├─ plan-execute.md                 3.8 KB  execute plan
              └─ grill.md                        3.1 KB  grill mode only
  task-log   ─┬─ task-log.md                     2.9 KB
              ├─ task-log-template.md            1.5 KB  write only
              └─ task-log-maintenance.md         3.7 KB  create, locate, conflict, prune
  self-learn ─┬─ self-learn.md                   3.5 KB
              ├─ self-learn-template.md          1.3 KB  draft or edit entry
              └─ self-learn-maintenance.md       2.0 KB  stats, list, forget, review
  ui-design  ─┬─ ui-design.md                    1.9 KB
              ├─ ui-design-rules.md              3.4 KB  build or review
              ├─ ui-design-review.md             1.9 KB  review only
              ├─ ui-design-template.md           0.7 KB  write DESIGN.md
              └─ grill.md (shared)               3.1 KB  grill mode only
  init       ───  settings.md                    0.4 KB
  clean      ───  plan.md (shared)               6.4 KB  explicit call only
```

1. **Tier 1 (The Router):** `SKILL.md` contains only frontmatter metadata, command definitions, and routing rules (4,849 B / ~1,212 tokens).
2. **Tier 2 (Targeted Detail):** Detailed references are read **only when their step is triggered**. An agent writing code never reads `task-log-maintenance.md`; an agent reviewing a diff never reads `plan-template.md`.

#### Enforced Byte & Token Metrics
Every skill and reference file is checked against hard limits by `scripts/check-skills.sh`:

```text
Skill                      SKILL.md References      Total  Est. Tokens
------------------------ ---------- ---------- ---------- ------------
grimoire                     4849 B    49576 B    54425 B        13606
```

- `SKILL.md` router is strictly capped at **10,000 B** (currently **4,849 B**).
- Every reference file is strictly capped at **8,000 B** (all currently at or below **6,379 B**).
- A coding task loads `SKILL.md` + `code-rules.md`: **9,571 B** (about **2,393 tokens**). A Large planning run loads `SKILL.md` + `plan.md` + `plan-template.md`: **13,231 B** (about **3,308 tokens**). Plan execution loads `SKILL.md` + `plan-execute.md`: **8,599 B** (about **2,150 tokens**). A UI build run loads `SKILL.md` + `ui-design.md` + `ui-design-rules.md`: **10,184 B** (about **2,546 tokens**), plus `ui-design-template.md` (690 B) when it writes `DESIGN.md`. A UI review run loads `SKILL.md` + `ui-design-review.md` + `ui-design-rules.md`: **10,091 B** (about **2,523 tokens**).

### Tested Compatibility Matrix

Symlink discovery and command routing have been verified on macOS:

| Tool | Supported Discovery Path | Explicit Invocation | Auto-Triggering | Status |
|---|---|---|---|---|
| **Claude Code** (v2.1+) | `~/.claude/skills/grimoire` | `/grimoire <sub-command>` | Yes (via description) | Verified |
| **OpenCode** (v2.3+) | `~/.agents/skills/grimoire`<br>`~/.claude/skills/grimoire` | `/grimoire <sub-command>`<br>`@grimoire <sub-command>` | Yes (via description) | Verified |
| **Codex** (v0.163+) | `~/.agents/skills/grimoire` | `$grimoire <sub-command>`<br>`/skills` | Yes (via description) | Verified |
| **Antigravity** (v1.5.17+) | `~/.gemini/config/skills/grimoire`<br>`~/.agents/skills/grimoire` | Auto-triggered via description | Yes (via description) | Verified |

*Note: In OpenCode, the custom command file (`opencode/commands/grimoire.md`) is linked into `~/.config/opencode/commands/` for first-class slash command completion.*

---

## Installation & Setup

### 1-Liner Quick Install

Review the install script before piping it to Bash:

```sh
curl -fsSL https://raw.githubusercontent.com/gilanggsb/grimoire/development/install.sh
```

Then install the latest Grimoire release:

```sh
curl -fsSL https://raw.githubusercontent.com/gilanggsb/grimoire/development/install.sh | bash
```

Remote installs resolve the latest `vX.Y.Z` release into `~/.local/share/grimoire` and symlink its skills into the agent directories. With git, the installer clones and checks the ref out detached; until the first release exists, it falls back to the default branch with a warning. Without git, it downloads a tarball (needs `curl` and `tar`); with no release, it falls back to `development`. To pin another tag or branch, pass `--ref` to Bash (or set `GRIMOIRE_REF`):

```sh
curl -fsSL https://raw.githubusercontent.com/gilanggsb/grimoire/development/install.sh | bash -s -- --ref development
# Equivalent: curl -fsSL https://raw.githubusercontent.com/gilanggsb/grimoire/development/install.sh | GRIMOIRE_REF=development bash
```

### Developer / Local Symlink Install

If you prefer to clone the repository manually or contribute to Grimoire:

```sh
# 1. Clone the repository
git clone https://github.com/gilanggsb/grimoire.git
cd grimoire

# 2. Preview changes safely
./install.sh --dry-run

# 3. Link all skills into agent directories
./install.sh
```

To clean up links later:
```sh
./install.sh --uninstall
```

The installer runs `scripts/check-skills.sh` before it links anything. It never overwrites a file or link that points somewhere else: it prints `SKIP` and leaves it. Remove that entry first if you want this clone's skill. Stale links that point into this clone are cleaned up.

### Manual Direct Copy (No Symlink)

If you prefer to install Grimoire directly without symlinks or keeping a local git repository:
Simply copy the [`skills/grimoire`](skills/grimoire) directory into your agent's skill path:
- For Claude Code: `cp -r skills/grimoire ~/.claude/skills/`
- For Codex / OpenCode: `cp -r skills/grimoire ~/.agents/skills/`
- For Antigravity: `cp -r skills/grimoire ~/.gemini/config/skills/`

---

## How to Use

### 1. Automatic Activation
Grimoire is designed to trigger automatically. When you ask your agent to plan a feature, fix a bug, review a diff, build or review UI, or track a multi-step task, the agent inspects Grimoire's router description and loads the relevant sub-command on its own.

### 2. Explicit Invocation
You can invoke specific sub-commands explicitly at any point. Invocation syntax differs by tool: use `/grimoire` in Claude Code/OpenCode and `$grimoire` in Codex.

```text
Claude Code:   /grimoire code-rules
               /grimoire plan
               /grimoire task-log
               /grimoire init
               /grimoire debug
               /grimoire self-learn
               /grimoire ui-design
               /grimoire clean

OpenCode:      /grimoire code-rules
               @grimoire task-log
               /grimoire ui-design

Codex:         $grimoire code-rules
               $grimoire task-log
               $grimoire ui-design
```

---

## Repository Authoring Rules

If you are contributing to or extending Grimoire, consult [`AGENTS.md`](AGENTS.md). `./scripts/check-skills.sh` enforces:
- `SKILL.md` frontmatter `name` matches the folder name (1-64 chars of `a-z`, `0-9`, single hyphens) and `description` is single-line, max 1024 characters, and contains "Use when" and "Not for".
- `metadata.version` is present in `X.Y.Z` form, and only the allowed frontmatter keys (`name`, `description`, `license`, `metadata.version`) appear.
- Size caps: `SKILL.md` <= 10,000 B and each file in `references/` <= 8,000 B.
- Every reference file mentioned in `SKILL.md` must exist, and every file in `references/` must be routed from `SKILL.md`.
- No symlinks inside a skill folder, `install.sh` init defaults match the docs, and OpenCode commands match valid sub-commands.

---

## Git Hooks

Enable hooks in a clone with `make hooks`; `install.sh` also enables them when run inside a clone.

- **pre-commit:** checks staged skill structure, version and changelog updates, token deltas, secrets, personal data, whitespace, conflict markers, and shell scripts when ShellCheck is available.
- **commit-msg:** requires a task or Conventional Commit subject, limits it to 72 characters, and requires a blank line before the body.
- **pre-push:** runs all skill checks and verifies each skill version has a `CHANGELOG.md` entry.

Growth of existing skill files is limited by `GRIMOIRE_MAX_DELTA_PCT` (default: `10`, in percent). New reference files do not count toward it, because they load only at their own step; each one still has the 8,000 B cap, and the total delta must be in `CHANGELOG.md`. In CI, the PR label `allow-large-delta` raises the limit to 25% for an intentional increase. To allow an intentional hygiene match, put `hygiene:allow` on the same added line. Bypass local checks only when necessary with `git commit --no-verify` or `git push --no-verify`.

Run hook tests with `make test-hooks`.

---

## CI and releases

CI (`.github/workflows/ci.yml`) runs on every PR and push to `development` and `main`:
- `make check` and `make test-hooks`.
- ShellCheck with `-S error`.
- On PRs: the version bump and `CHANGELOG.md` check against the base branch.
- PRs to `main` must come from `development`.

The release (`.github/workflows/release.yml`) uses one version for the whole repo. `scripts/release-version.sh` reads it from the top `## [X.Y.Z] - YYYY-MM-DD` heading in `CHANGELOG.md`. While the top heading is `## [Unreleased]`, no tag is made.

To release:
1. Rename the `## [Unreleased]` heading to the new version and date.
2. Merge to `main`.
3. When CI passes, the workflow creates the tag `vX.Y.Z` and a GitHub Release. That section of `CHANGELOG.md` is the release notes.

The first release is `v0.1.0`. While the version is 0.x, rules may change between minor versions. The per-skill `metadata.version` is separate from the repo version. Never create tags by hand.

Set branch protection on `main` and require the CI `check` job.

---

## References & Sources

Grimoire synthesizes battle-tested patterns from the AI engineering community:
- **`plan`** distills the planning ideas of [obra/superpowers](https://github.com/obra/superpowers) (`brainstorming`, `writing-plans`, `executing-plans`) at well under half the tokens per phase (planning ~2.8K vs ~6.4K, execution ~1.8K vs ~4.6K), adds stable task IDs, dependencies, the "considered, not built" test, and test-first learning capture from [EveryInc/compound-engineering-plugin](https://github.com/EveryInc/compound-engineering-plugin), and borrows the plan-on-disk idea from [OthmanAdi/planning-with-files](https://github.com/OthmanAdi/planning-with-files) without hooks.
- **`code-rules`** adapts and formalizes [Andrej Karpathy's observations on LLM coding pitfalls](https://x.com/karpathy/status/2015883857489522876) (via [multica-ai/andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills)): addressing silent architectural assumptions, speculative over-engineering, unrequested adjacent edits, and unverified completion claims.
- **Grill mode** (`plan` and `ui-design`) combines and rewrites (no copied text) ideas from five interview skills. Grimoire adds the one-time offer, the plain-language rule for technical questions, and the `Open` line.
  - [mattpocock/skills `grilling`](https://github.com/mattpocock/skills/blob/main/skills/productivity/grilling/SKILL.md) (MIT): walk the decision tree, recommend an answer to every question, the agent finds facts and the user decides.
  - [obra/superpowers `brainstorming`](https://github.com/obra/superpowers/blob/main/skills/brainstorming/SKILL.md) (MIT): ask only what changes the result, open questions for purpose, play the decisions back.
  - [github/spec-kit `clarify`](https://github.com/github/spec-kit/blob/main/templates/commands/clarify.md) (MIT): short replies that accept a recommendation, a list of unresolved items.
  - [pbakaus/impeccable `shape`](https://github.com/pbakaus/impeccable/blob/main/.claude/skills/impeccable/reference/shape.md) (Apache-2.0): the UI decision list, small rounds, no questions about CSS values.
  - [jasonku09/grill-with-ui](https://github.com/jasonku09/grill-with-ui) (MIT): up to 3 lettered questions per round, routine decisions apart from risky ones.
- **`ui-design`** combines and rewrites (no copied text) ideas from four UI skills. Grimoire adds the `DESIGN.md` flow, the ask-first style gate with trend search, the stop rule when the agent cannot ask, generic mobile rules, and one review format. It drops scores, detector scripts, style databases, and remote rule fetches.
  - [anthropics/skills `frontend-design`](https://github.com/anthropics/skills/tree/main/skills/frontend-design) (Apache-2.0): subject and audience first, a token set before code, a check against generic defaults, empty and error states.
  - [pbakaus/impeccable](https://github.com/pbakaus/impeccable) (Apache-2.0): mode by surface, keep identity on refinement, P0-P3 severity, persona walk, the "could fit any product" test, most anti-generic patterns.
  - [vercel-labs/web-interface-guidelines](https://github.com/vercel-labs/web-interface-guidelines) (MIT): forms, focus, keyboard, touch targets, reduced motion, URL state, optimistic updates with Undo.
  - [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) (MIT): breakpoint checks, WCAG AA contrast, one SVG icon set, wrap instead of clip.

---

## License

MIT. See [`LICENSE`](LICENSE) for details.
