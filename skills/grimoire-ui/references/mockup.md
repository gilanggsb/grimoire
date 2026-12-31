# UI mockup

Build mode only. Review mode never uses it.

## Offer

- Offer once, in one line, in the user's language, after the grill playback or the style choice and before the first UI edit: "Want a quick HTML mockup before I build it?"
- Offer only for a new screen, page, or style with a look-and-feel decision still open. A direct request ("show me a mockup") starts at once.
- Skip it for a small change under an existing DESIGN.md, when no look-and-feel decision is open, when the user is unreachable or told you to decide alone, or when the project has Storybook or a preview route; build a story or preview there instead.

## Build

- Write one self-contained HTML file per screen at `.grimoire/mockups/<screen>.html`: no external scripts, fonts, or network calls. Do not commit it, unless a plan asks for it: then save it where the plan says and commit it with the plan.
- Use DESIGN.md tokens as CSS variables and follow `references/rules.md`.
- Use real content: typical, very long, and empty. Show the loading, empty, and error states the screen needs.
- Give the user the file path. If you can render, attach captures at 375 px and 1440 px; otherwise state "not visually verified".

## Revise and finish

- Allow at most 2 revision rounds. Then list what is still open and ask whether to build.
- Overwrite the file on each revision. Record decisions in the plan file; style goes in DESIGN.md.
- The mockup is throwaway. Build the real UI with the project's components and tokens; never copy its markup or inline styles.
- Delete the file after the real UI is built, and delete `.grimoire/mockups/` when it is empty. A plan's mockups go when the plan is deleted.
