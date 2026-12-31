# Plan UI

Step 3 of `SKILL.md`: run after the user picks the approach and before you write tasks, when the work adds or changes a screen, page, component, route, or user flow. Backend-only work skips this file. `<plan-id>` is the plan file name without `.md`.

## With grimoire-ui

1. Flow, without asking: 2 or more screens, steps, or routes: read `grimoire-ui/references/flow.md` and write the flow under `## Flow` in the plan. One screen: one line `entry -> screen -> exit` in the `UI` line.
2. Mockup: offer it per `grimoire-ui/references/mockup.md` (once, only for a new screen or style with a look-and-feel decision open; a direct request starts at once). No design source and a mockup is coming: run `grimoire-ui` build steps 1-3 first.
3. Save each mockup at `.grimoire/plans/<plan-id>/<screen>.html`, not `.grimoire/mockups/`. It is committed with the plan. At most 2 revision rounds, all before the plan is shown for approval.
4. Write each look-and-feel decision the mockup settled as a short phrase in the `UI` line, so the plan still works if a file is missing.

## Without grimoire-ui

Write one line per goal (`entry -> screen -> ... -> exit`) and the screen list in the `UI` line. No mockup. Add `grimoire-ui not installed: minimal flow, no mockup` to `Assumptions`, and suggest installing it in the plan summary.

## In the plan

- Header: `**UI:** <## Flow, or the flow line>; mockups: <paths>; <decisions>`.
- Each task that builds or changes a screen: `- Mockup: <path>` (or `none: <reason>`). Flow acceptance criteria go in the task that builds that step.
- One approval covers the flow and the mockups: list the mockup paths in the plan summary. Never ask for a separate mockup approval. A mockup change after approval is a re-plan.
- Unreachable user, or told to decide alone: write the flow and skip the mockup.
