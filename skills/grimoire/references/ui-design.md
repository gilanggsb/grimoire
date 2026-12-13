Project and user instructions override this skill.

# UI design

## When it runs

Run this sub-command when you build, style, or review UI, or when you create or update DESIGN.md.
Enter review mode inside code-rules review when the diff changes UI files.

## Build mode

1. Check DESIGN.md at the project root and inspect token sources: the Tailwind theme, CSS variables, tokens.json, the mobile theme, and any existing design system.
2. If a design source exists, follow it without debate. If code has tokens but no DESIGN.md, offer to summarize those tokens in DESIGN.md.
3. If no source exists, ask what the product is and who it serves. If a web search tool exists, search current UI trends for that product type up to three times. Use generic terms only. Never send project names or details. If no such tool exists, say that live trend checks were not done. Offer three style options. For each, give a name, example or source, fit, and risk. Mark one recommendation and explain why. Do not recommend a trend that misses the audience or surface. Keep every option accessible. Let the user choose. Write DESIGN.md at the project root, then code.
4. If you cannot ask the user and no design source exists, stop. Report NEEDS_CLARIFICATION. Do not search.
5. If you can render or capture a view, check 375 px and 1440 px widths. Otherwise state: "not visually verified".
6. For later UI work, read DESIGN.md before the first UI edit. When style changes, update DESIGN.md in place. Do not keep a history log.

## Reference routing

- Step 1: read this file only; use the project design source when one exists.
- Step 2: read ui-design-rules.md before applying existing rules.
- Step 3: read ui-design-template.md before writing DESIGN.md, and read ui-design-rules.md before choosing options.
- Step 4: read no extra reference; stop and report.
- Step 5: read ui-design-rules.md before the render check.
- Step 6: read ui-design-rules.md before the UI edit and ui-design-template.md when updating DESIGN.md.
- Review mode: read ui-design-review.md and ui-design-rules.md before reporting findings.
