# UI/UX Grill

Use in build mode when 2 or more UI/UX decisions are still open, or when the user asks to be grilled on UI/UX. Never use in review mode.

## Interview mechanics

- If the `grimoire` skill is installed, also apply its `grill` mode for interview mechanics (at most 3 independent questions per round, lettered choices with `Recommended:` and main downside, plain-language technical questions, and decision playback before building).
- Without `grimoire`: inspect the repo and `DESIGN.md` first, ask at most 3 numbered independent questions per message with a `Recommended:` option and downside, then play back decisions (assumptions and `Open` items apart) and wait for confirmation before editing.

## UI/UX decisions to cover

Never re-ask what `DESIGN.md`, tokens, or the design system already settle. Cover only what is still open:

- audience, main job, and what the screen shows first
- entry points, roles, permissions, and where the flow ends
- real content extremes: none, typical, very long, and very many items
- states: loading, empty, error (with recovery copy), success, and no permission
- small screens, keyboard/accessibility needs, languages/RTL, and light/dark themes (when supported)
- what must not change

Do not ask for CSS values. For a look-and-feel doubt that words cannot settle, offer the mockup in `references/mockup.md`.
