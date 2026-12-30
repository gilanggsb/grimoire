# UI design rules

## Visual

- Use one or two typefaces.
- Set a clear type scale and weight system.
- Keep tracking no tighter than -0.04em.
- Keep display text at or below 6rem.
- Keep body lines near 65–75 characters.
- Keep related items close and separate unrelated groups.
- Give headings more space above than below.
- Use nested radii that share a common center.
- Pair layered shadows with a crisp border.
- Tint neutral and secondary colors toward the background hue.
- Set color-scheme, theme color, caret color, scrollbar style, and focus style.
- Size with CSS rules, not JavaScript measurements.
- Put the product's most characteristic element first in a hero.
- Use one intentional motion moment.
- Tie other motion to a user action.
- Animate transform or opacity, not layout properties.
- Never use `transition: all`.
- Respect reduced-motion settings.
- Add a pause control for motion longer than five seconds.
- Use numerals for counts and units.
- If the project supports light and dark themes, check contrast, borders, focus rings, and semantic tokens in both modes.

## UX, accessibility, and state

- Design hover, focus, disabled, loading, error, empty, and content states.
- Make empty states point to a useful next action.
- Explain what failed and how to fix it; never show raw errors or stack traces to users.
- Keep button labels visible while loading.
- Match skeleton shapes to the final content.
- Roll back a failed optimistic update or provide Undo.
- Confirm destructive actions.
- Keep UI state in the URL when it represents navigation or a view.
- Use real links for navigation.
- Label every form control.
- Place field errors beside their fields and connect them programmatically.
- Do not disable submit before validation.
- Use the correct input type, autocomplete, and inputmode.
- Warn before losing unsaved changes.
- Allow pasting one-time codes.
- Keep all flows keyboard-operable: logical Tab order, Enter/Space activate controls, Escape closes overlays, and focus returns to the trigger.
- Give every gesture, including drag and swipe, a tap or keyboard alternative.
- Keep focus visible and clear of sticky or overlay content.
- Keep tab order logical.
- Meet WCAG AA contrast: 4.5:1 for normal text and 3:1 for large text.
- Do not use color as the only status signal.
- Give icon-only controls an accessible name.
- Announce async updates politely.
- Show a pointer cursor on clickable controls.
- Wrap text, chips, and badges instead of clipping them.
- Handle long content and translation expansion cleanly; if the project supports RTL, use logical CSS properties (start/end).

## Generic mobile

- Make touch targets at least 44 px; use 48 px where space allows.
- Respect device safe areas.
- Use dynamic, scalable text.
- Use at least 16 px text in inputs.
- Never disable zoom or paste.
- Test narrow and wide layouts.

## Anti-generic

- Apply these rules only when the project has no design system of its own.
- Let the project design system and DESIGN.md always win.
- Avoid a hero made from a large number, small label, and gradient accent.
- Avoid highlighting one headline word without a clear reason.
- Avoid all-caps eyebrow labels.
- Avoid uniform icon-heading-text card grids.
- Avoid nested cards and repeated rounded cards with matching shadows.
- Avoid gradient text, decorative blur, and glass effects.
- Avoid one-sided color bars on rounded boxes.
- Avoid default signature palettes.
- Avoid middle-dot strings, trailing arrows, and fake technical monospace styling.
- Do not use emoji or Unicode glyphs as icons.
- Use one consistent SVG icon set.
- Do not use sparklines or progress rings instead of content.
- Do not number sections without a real sequence.
- Do not add a modal unless the task needs interruption.
