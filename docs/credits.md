# Credits

Grimoire combines patterns from the AI engineering community. This page lists each source and its license. Where it says "no copied text", Grimoire rewrote the ideas in its own words.

## `plan`

`plan` distills the planning ideas of [obra/superpowers](https://github.com/obra/superpowers) (`brainstorming`, `writing-plans`, `executing-plans`) at well under half the tokens per phase (planning ~2.8K vs ~6.4K, execution ~1.8K vs ~4.6K).

It adds stable task IDs, dependencies, the "considered, not built" test, and test-first learning capture from [EveryInc/compound-engineering-plugin](https://github.com/EveryInc/compound-engineering-plugin). It borrows the plan-on-disk idea from [OthmanAdi/planning-with-files](https://github.com/OthmanAdi/planning-with-files) without hooks.

## `code-rules`

`code-rules` adapts and formalizes [Andrej Karpathy's observations on LLM coding pitfalls](https://x.com/karpathy/status/2015883857489522876) (via [multica-ai/andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills)). It addresses silent architectural assumptions, speculative over-engineering, unrequested adjacent edits, and unverified completion claims.

The 0.17.0 additions take ideas, not text, from [obra/superpowers](https://github.com/obra/superpowers) `verification-before-completion` and `test-driven-development` (show the failing run, do not trust a "done" report), [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) (never weaken a check to pass, review tests first, keep logic in its owning layer, secret scans that list file names only), and [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) (list what a change reaches, reuse before a new dependency). All MIT.

The 0.23.0 `test-strategy.md` takes ideas, not text, from [obra/superpowers](https://github.com/obra/superpowers) `testing-anti-patterns` (MIT: do not mock what you do not understand, test real behavior), [anthropics/skills](https://github.com/anthropics/skills) `webapp-testing` (Apache-2.0: use the project's own runner), the `k6-load-testing` skill in [sickn33/antigravity-awesome-skills](https://github.com/sickn33/antigravity-awesome-skills) (confirm target, limits, stop condition, and cleanup before a load test; no license stated, so no text used), and the [PactFlow skill](https://docs.pact.io/ai_tools/pactflow-skill) (assert types, not exact values). The level table and the load-test trigger are Grimoire's own.

## Grill mode (`plan` and `ui-design`)

Grill mode combines and rewrites (no copied text) ideas from five interview skills. Grimoire adds the one-time offer, the plain-language rule for technical questions, and the `Open` line.

- [mattpocock/skills `grilling`](https://github.com/mattpocock/skills/blob/main/skills/productivity/grilling/SKILL.md) (MIT): walk the decision tree, recommend an answer to every question, the agent finds facts and the user decides.
- [obra/superpowers `brainstorming`](https://github.com/obra/superpowers/blob/main/skills/brainstorming/SKILL.md) (MIT): ask only what changes the result, open questions for purpose, play the decisions back.
- [github/spec-kit `clarify`](https://github.com/github/spec-kit/blob/main/templates/commands/clarify.md) (MIT): short replies that accept a recommendation, a list of unresolved items.
- [pbakaus/impeccable `shape`](https://github.com/pbakaus/impeccable/blob/main/.claude/skills/impeccable/reference/shape.md) (Apache-2.0): the UI decision list, small rounds, no questions about CSS values.
- [jasonku09/grill-with-ui](https://github.com/jasonku09/grill-with-ui) (MIT): up to 3 lettered questions per round, routine decisions apart from risky ones.

## `ui-design`

`ui-design` combines and rewrites (no copied text) ideas from four UI skills. Grimoire adds the `DESIGN.md` flow, the ask-first style gate with trend search, the stop rule when the agent cannot ask, generic mobile rules, and one review format. It drops scores, detector scripts, style databases, and remote rule fetches.

- [anthropics/skills `frontend-design`](https://github.com/anthropics/skills/tree/main/skills/frontend-design) (Apache-2.0): subject and audience first, a token set before code, a check against generic defaults, empty and error states.
- [pbakaus/impeccable](https://github.com/pbakaus/impeccable) (Apache-2.0): mode by surface, keep identity on refinement, P0-P3 severity, persona walk, the "could fit any product" test, most anti-generic patterns.
- [vercel-labs/web-interface-guidelines](https://github.com/vercel-labs/web-interface-guidelines) (MIT): forms, focus, keyboard, touch targets, reduced motion, URL state, optimistic updates with Undo.
- [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) (MIT): breakpoint checks, WCAG AA contrast, one SVG icon set, wrap instead of clip.

## `grimoire-refactor`

`grimoire-refactor` combines and rewrites (no copied text) ideas from three refactor skills. Grimoire adds the behavior map, characterization tests before the first edit, the rule that existing tests stay unchanged, the dead-code caller search, the "Not touched" list, and a benchmark fixture.

- [addyosmani/agent-skills `code-simplification`](https://github.com/addyosmani/agent-skills/blob/main/skills/code-simplification/SKILL.md) (MIT): understand before you touch code, readability over fewer lines, keep comments that say why, one change at a time.
- [anthropics/claude-plugins-official `code-simplifier`](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/code-simplifier) (Apache-2.0): keep behavior exact, default to recently changed code, no nested ternaries or dense one-liners.
- [github/awesome-copilot `refactor` and `refactor-plan`](https://github.com/github/awesome-copilot/tree/main/skills/refactor-plan) (MIT): small steps with a test run after each, add tests first when there are none, a phased plan with checks and rollback for large refactors.

## `security-audit`

`security-audit` takes ideas, not text, from three sources and rewrites them in its own words. Grimoire adds the explicit-only trigger, the source-to-sink trace with an attempt to disprove each finding, the same-pattern search, the single overwritten report file, and a benchmark fixture.

- Cloudflare's security-audit skill.
- Trail of Bits skills.
- Anthropic's security review action.

## `grimoire-study`

`grimoire-study` combines and rewrites (no copied text) ideas from five study and tutor projects. Grimoire adds the single skippable setup question, first practice questions as the level check, the two-place rule for community sources, the comeback mode after a gap, the repo change check, and the 60-line progress limit.

- [sanyuan0704/sanyuan-skills `sigma`](https://github.com/sanyuan0704/sanyuan-skills) (MIT): diagnose first, a hint ladder, counter-examples for wrong beliefs, a 4-point mastery rubric with a confidence check, doubling review intervals.
- [mattpocock/skills `teach`](https://github.com/mattpocock/skills) (MIT): the learner's goal first, cite only sources opened in the session, quiz options of equal length with a varied answer position.
- [DrCatHicks/learning-opportunities](https://github.com/DrCatHicks/learning-opportunities) (CC-BY-4.0): exercises from the user's own code (predict then check, rewrite then compare, explain back), stop offering after the user declines.
- [bevibing/tutor-skills](https://github.com/bevibing/tutor-skills) (MIT): per-concept tracking with attempts and error notes, sessions that drill weak areas, codebase mode.
- [Professional-X/StudyCoach](https://github.com/Professional-X/StudyCoach) (MIT): a backward plan from the exam date to weekly targets.

## License

Grimoire is MIT. See [`LICENSE`](../LICENSE).
