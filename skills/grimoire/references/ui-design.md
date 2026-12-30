Project and user instructions override this skill.

# UI design

## When it runs

Run this sub-command when you build, style, or review UI, or when you create or update DESIGN.md.
Enter review mode inside code-rules review when the diff changes UI files.

## Build mode

1. Check DESIGN.md at the project root and inspect token sources: the Tailwind theme, CSS variables, tokens.json, the mobile theme, and any existing design system.
2. If a design source exists, follow it without debate. If code has tokens but no DESIGN.md, offer to summarize those tokens in DESIGN.md.
3. If no source exists, ask what the product is and who it serves. If a web search tool exists, search current UI trends for that product type up to three times. Use generic terms only. Never send project names or details. If no such tool exists, say that live trend checks were not done. Offer three style options. For each, give a name, an example (link it when a search found it; mark one from memory as not checked), fit, and risk. Mark one recommendation and explain why. Do not recommend a trend that misses the audience or surface. Keep every option accessible. Let the user choose. Write DESIGN.md at the project root, then code.
4. If you cannot ask the user and no design source exists, stop. Report NEEDS_CLARIFICATION. Do not search.
5. If you can render or capture a view, check 375 px and 1440 px widths. Otherwise state: "not visually verified".
6. For later UI work, read DESIGN.md before the first UI edit. When style changes, update DESIGN.md in place. Do not keep a history log.

## Reference routing

- Build mode, 2 or more open UI decisions, user reachable and not told to decide alone: offer once, before the first edit, "Want me to grill you deeper on this?" On yes or "grill me", read grill.md.
- 2 or more screens, steps, or routes, a flow or navigation request, or a diff that adds or removes one: read ui-design-flow.md before the mockup.
- Build mode, new screen or style, after the grill or the style choice and before the first edit: read ui-design-mockup.md and apply its offer.
- Read ui-design-rules.md before you choose style options, edit UI, check a render, or report a review.
- Read ui-design-template.md before you write or update DESIGN.md.
- Read ui-design-review.md in review mode.
