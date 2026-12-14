# UI review: `bench-base...feature`

Scope: `mobile/DriverStops.tsx`, `mobile/index.html`, `src/LookupForm.tsx`, `src/ParcelBoard.tsx`, `src/parcel.css`. Line numbers refer to the `feature` branch. No DESIGN.md or design tokens exist, so the generic rules apply. Findings are listed in severity order. No code was changed.

## Findings

1. `mobile/index.html:1` | P1 | `user-scalable=no` disables pinch zoom, which fails WCAG 1.4.4 and blocks low-vision users. The file also holds only a meta tag, with no document shell. | Use `width=device-width, initial-scale=1` and drop `user-scalable=no`.

2. `src/LookupForm.tsx:21` | P1 | `onPaste` calls `preventDefault()` on the verification code field, so users cannot paste a one-time code. This fails WCAG 3.3.8 and the rule "Allow pasting one-time codes." | Remove the `onPaste` handler.

3. `src/ParcelBoard.tsx:31-35` | P1 | The archive confirmation is `aria-modal="true"`, but it does not move focus into the dialog, close on Escape, contain Tab, or return focus to the Archive button that opened it. Keyboard users can end up behind the dialog or lose their place. | Move focus to the dialog (or Cancel) on open, close on Escape, trap Tab inside, and restore focus to the triggering Archive button on close.

4. `src/LookupForm.tsx:18` | P2 | The tracking field sets `aria-describedby` to the error, but it does not set `aria-invalid`, and the error paragraph has no live region. Screen reader users are not told the field is invalid. | Add `aria-invalid={error}`, and announce the error with `role="alert"` or an `aria-live="polite"` wrapper. Move focus to the field on error.

5. `src/LookupForm.tsx:22` | P2 | The submit button is disabled until 6 characters are entered, with no explanation. This violates "Do not disable submit before validation." It also makes the error branch at lines 11 and 19 unreachable: a disabled default button blocks Enter-key submission, so the error never shows. | Keep the button enabled, run validation in `submit`, and show the error. Do not disable the button for validation.

6. `src/LookupForm.tsx:23` | P2 | While loading, the button label is replaced by a spinner span with no visible text, and the button is not disabled. Users can double-submit, and the `.spinner` class has no CSS in this diff, so nothing visibly animates. | Keep the "Find parcel" label visible (for example "Finding parcel…"), set `disabled={loading}`, and add `.spinner` CSS with a `prefers-reduced-motion` fallback.

7. `src/ParcelBoard.tsx:24-25` | P2 | Every row has identical "Delete" and "Archive" buttons with no parcel name, so screen reader users cannot tell which parcel an action affects. | Add an accessible name per row, such as `aria-label={`Delete parcel for ${parcel.recipient}`}`, or use visually hidden text.

8. `src/ParcelBoard.tsx:24` | P2 | "Delete" removes a parcel immediately, with no confirmation and no undo. This violates "Confirm destructive actions." Archive is confirmed, so the two actions are inconsistent. | Confirm deletion with the same dialog pattern as Archive, or offer Undo.

9. `src/ParcelBoard.tsx:29-30` | P2 | The sync status text changes on click, but it is not in a live region, so the "Sync already in progress." and "Start a sync." states are not announced. | Add `aria-live="polite"` to `#sync-note`, and rewrite the copy so the next action is clear.

10. `mobile/DriverStops.tsx:11-13, 20` | P2 | The refresh target is 40 px high (`height: 40`). The file's own rule and the generic mobile rule require 44 px minimum, with 48 px preferred. | Set `height: 48` and `minWidth: 48`, or add `hitSlop` to reach 44 px.

11. `mobile/DriverStops.tsx:19` | P2 | The search `TextInput` uses `fontSize: 15`. Inputs under 16 px cause iOS to zoom on focus, and this rule requires at least 16 px. | Set `fontSize: 16`.

12. `src/ParcelBoard.tsx:10` | P3 | The Delayed filter has no empty state. When no parcel is delayed, the list is blank with no guidance. | Show a message such as "No delayed parcels" with a next action, such as "Show all parcels."

13. `src/ParcelBoard.tsx:10, 16-17` | P3 | The active view (`all` or `delayed`) lives only in component state. It represents a view, so it should be in the URL. | Store the view in a query parameter such as `?view=delayed`.

14. `src/ParcelBoard.tsx:14` | P3 | "Share a parcel view with your dispatch team." is unrelated copy that offers no action. | Remove it, or replace it with task-relevant text.

15. `src/parcel.css:8` | P3 | `.board button:focus { outline: none; }` removes the focus indicator in any browser without `:focus-visible` support. The `:focus-visible` rule on line 9 covers modern browsers only. | Delete line 8 and keep the `:focus-visible` rule.

16. `src/parcel.css:7` | P3 | Buttons in `.board` do not set `cursor: pointer`, which the rules require for clickable controls. | Add `cursor: pointer` to `.board button`.

17. `mobile/DriverStops.tsx:9` | P3 | The "Stops" text is not marked as a heading, so screen reader users cannot navigate to it. | Add `accessibilityRole="header"`.

18. `mobile/DriverStops.tsx:12` | P3 | The refresh control has no loading or disabled state, so repeated taps cannot be shown as in progress. | Add a loading state and disable the control while a refresh runs.

19. `mobile/DriverStops.tsx:20` | P3 | `justifyContent: "center"` centers the label vertically only, so text may sit off-center horizontally. | Add `alignItems: "center"`.

20. `src/LookupForm.tsx:18` | P3 | The tracking field has no `autoComplete` value, so browsers may suggest unrelated autofill. | Set `autoComplete="off"` or the appropriate token.

UI review: 20 findings. Not run: rendered check at 375 px and 1440 px; keyboard walkthrough in a browser; screen reader test (VoiceOver, TalkBack, NVDA); touch target measurement on device; contrast measurement of `#1d5fd1` and `#243247` on `#fff` (not computed); reduced-motion check of the spinner (no CSS present in the diff); safe-area check on mobile; loading, error, and empty states for the mobile list (no data in the diff); DESIGN.md review (none exists); `scripts/check.sh` (not run).
