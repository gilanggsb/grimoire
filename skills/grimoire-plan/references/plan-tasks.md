# Plan Tasks

Step 4 of `SKILL.md`. The Read first rule stays in `SKILL.md`.

## Write tasks

- A task is the smallest unit with its own test and a deliverable a reviewer could reject on its own. Fold setup, config, and docs into the task that needs them.
- Each task names its files, its interface (signature or contract), the test that proves it, and its check: "task -> verify: command -> expected result".
- Write decisions, not code: signatures, test names, assertions. No function bodies.
- Give each task a stable ID (T1, T2, ...). Never renumber; a new task takes the next unused ID.
- Set Created and Updated to the current time.
- Order tasks so each one leaves the project working and testable. Name dependencies with `Waits on`; a task with none may ship separately. Run one task at a time unless all three hold: `Waits on: none`, no shared file, and the user allows several agents.
- Name any approval-gated change (new dependency, public API, migration) in the task that needs it. For a new dependency, record the `code-rules` MUST 13 check and the pinned version. No step pipes a download into a shell.
- Security: if the change creates or alters a path for auth, sessions, tokens, money, uploads, permissions, crypto, trust-boundary input, or an outside integration, name up to 3 risks in `Security`, each with the task and test covering it. Repo and docs first, then at most one web search round, for facts that move (a CVE, a protocol change); keep project names, internal paths, hosts, and credentials out of queries. Else `Security: none: <reason>`.
- UI work: add a first task that runs `grimoire-ui` build steps 1-3 (find or write `DESIGN.md`) before any UI task, unless `references/plan-ui.md` already ran them. Each UI task gets its `Mockup` line.
- Set edge cases per `code-rules` (read `references/code-rules-edge-cases.md` in `grimoire`).

## Self-review before you show it

1. Coverage: every requirement maps to a task. Add a task for each gap.
2. Decisions: each task leaves the implementer one reasonable thing to write.
3. Names: types, signatures, and paths match across tasks.
4. Risks: the failure modes most likely to bite have a test in some task.
5. Proportion: a plan longer than the change it describes is a transcript. Cut it.
6. Dependencies: every `Waits on` ID exists, and no two tasks wait on each other.

Fix issues inline. Do not re-review.
