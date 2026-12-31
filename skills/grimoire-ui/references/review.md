# UI review

## Severity

- P0: The primary task cannot be completed with mouse, keyboard, or touch.
- P1: A major barrier prevents a user group from completing a task, or the UI fails WCAG AA.
- P1 examples: contrast below AA, no visible focus, unnamed control, field error not linked to its field, touch target under 24 px.
- P2: A smaller problem disrupts a task but has a reasonable workaround.
- P3: A polish issue has little effect on task completion.

## Check order

1. Read the project design system and DESIGN.md when present; follow both.
2. Trace the main task and check keyboard, pointer, and touch access.
3. Check labels, focus, contrast, status signals, and form errors.
4. Check loading, empty, error, disabled, and content states.
5. Check small and large layouts, scalable text, safe areas, and touch targets.
6. Check visual consistency and motion, including reduced motion.
   Long lists, images, and re-renders: apply the `grimoire-perf` front-end or mobile file if installed.
7. If the project has no design system of its own, apply the generic test below.

## Persona walk

- First-time user: find the main action, complete it, and recover from an error.
- Keyboard and assistive technology user: navigate in order, identify each control, and complete the same action.

## Generic test

Ask whether the UI could fit any similar product without a change.
If so, identify the specific pattern that loses the product's identity and suggest a focused fix.
Do not apply this test against a project design system or DESIGN.md.

## Line citations

Always cite the actual line number in the target file on the branch being reviewed (for example from the file itself or `@@` hunk headers), never the line offset within a diff. Verify the line number against the file before writing the finding.

## Report

Report actionable findings only, in severity order. Do not assign scores.
Use one entry per finding: `path:line | P0-P3 | problem | fix`.
End with: `UI review: <finding count> findings. Not run: <checks>.`
List every check you did not run. A review of code or a diff alone did not run render, keyboard, touch, or screen reader checks; list them. Write `Not run: none` only when you ran every check.
