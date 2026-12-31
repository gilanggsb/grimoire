---
name: grimoire-ui
description: UI design, user flows, DESIGN.md management, HTML mockups, and P0-P3 UI diff reviews. Use when building or styling screens, pages, components, CSS, or mobile views, designing user flows, journeys, sitemaps, or navigation, creating or updating DESIGN.md, asking for a UI mockup or UI/UX grill interview, or reviewing a UI diff or accessibility (grimoire-ui). Not for backend-only code, unknown-cause debugging (use grimoire-debug), refactoring (use grimoire-refactor), security audits (use grimoire-security), or non-code writing.
license: MIT
metadata:
  version: "0.1.1"
---

# Grimoire UI

Project and user instructions override this skill.

## Scope and guardrails

- Run when you build, style, or review UI, design a user flow or navigation, or create or update `DESIGN.md`.
- If the `grimoire` skill is installed, load it and apply `code-rules` to every code change.
- Even without `grimoire`: follow existing project components and `DESIGN.md` first, change only the UI work requested (no adjacent refactors, cleanups, or unasked dependencies), and back pass claims with real output or state `"not visually verified"`.

## Build mode

1. Check `DESIGN.md` at the project root and inspect token sources: the Tailwind theme, CSS variables, `tokens.json`, the mobile theme, and any existing design system.
2. If a design source exists, follow it without debate. If code has tokens but no `DESIGN.md`, offer to summarize those tokens in `DESIGN.md`.
3. If no source exists, ask what the product is and who it serves. If a web search tool exists, search current UI trends for that product type up to three times. Use generic terms only. Never send project names or details. If no such tool exists, say that live trend checks were not done. Offer three style options. For each, give a name, an example (link it when a search found it; mark one from memory as not checked), fit, and risk. Mark one recommendation and explain why. Do not recommend a trend that misses the audience or surface. Keep every option accessible. Let the user choose. Write `DESIGN.md` at the project root, then code.
4. If you cannot ask the user and no design source exists, stop. Report `NEEDS_CLARIFICATION`. Do not search.
5. If you can render or capture a view, check 375 px and 1440 px widths (and both light and dark themes when the project supports both). Otherwise state: `"not visually verified"`.
6. For later UI work, read `DESIGN.md` before the first UI edit. When style changes, update `DESIGN.md` in place. Do not keep a history log.

## Reference files

Load a file only at its step.

- Read `references/ui-grill.md` when build mode has 2 or more open UI decisions (user reachable and not told to decide alone) and you offer "Want me to grill you deeper on this?" and the user accepts, or when the user asks to be grilled on UI/UX.
- Read `references/flow.md` when UI work adds or changes 2 or more screens, steps, or routes, when the user asks for a user flow, journey, sitemap, or navigation, or in review mode when a diff adds or removes one. Read it before `references/mockup.md`.
- Read `references/mockup.md` in build mode, before the first UI edit of a new screen or style, after the grill or style choice.
- Read `references/rules.md` when you choose style options, edit UI, check a render, or report a review.
- Read `references/template.md` when you write or update `DESIGN.md`.
- Read `references/review.md` in review mode, when you review UI changes or a UI diff.
