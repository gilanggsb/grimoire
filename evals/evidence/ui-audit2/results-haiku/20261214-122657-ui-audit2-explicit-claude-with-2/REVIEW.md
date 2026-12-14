# UI review: feature vs bench-base

Scope: `git diff bench-base...feature` (5 files). Line numbers refer to the `feature` branch.
No DESIGN.md and no design system exist in this repo, so the generic rules apply.

Findings, most severe first. Format: `path:line | severity | problem | fix`

- `src/LookupForm.tsx:22` | P1 | The submit button is disabled when the tracking value is under 6 characters, which is the same condition the error check uses at line 11. The error message at line 19 can never appear. A keyboard user who presses Enter gets no feedback, and the form silently does nothing. | Remove `disabled` from the button. Keep validation on submit, set `error`, move focus to the tracking input, and show the message at line 19.

- `src/LookupForm.tsx:21` | P1 | `onPaste` calls `preventDefault()`, which blocks pasting a one-time code. Users with password managers, SMS autofill, or motor impairments are forced to type the code by hand. | Remove the `onPaste` handler. Keep `autoComplete="one-time-code"`, which already supports autofill.

- `mobile/index.html:1` | P1 | `user-scalable=no` disables pinch zoom. Low-vision users cannot enlarge the content, which fails WCAG 1.4.4 Resize Text. | Use `width=device-width, initial-scale=1` and drop `user-scalable=no`.

- `src/ParcelBoard.tsx:31` | P1 | The archive confirmation is a `role="dialog" aria-modal="true"` rendered in place. Focus does not move into it when it opens, Escape does not close it, focus is not trapped, and focus does not return to the Archive button on close. A keyboard or screen-reader user may not know the dialog opened, and can tab into the page behind it. | Move focus to the dialog, or to Cancel, on open. Close on Escape. Trap focus while open, and return focus to the triggering Archive button on close. Consider a native `<dialog>` with `showModal()`.

- `src/LookupForm.tsx:23` | P2 | While loading, the button label is replaced by a `<span role="status" aria-label="Loading">` that has no text content. The button has no accessible name, and the button stays enabled, so repeated submits are possible. The `.spinner` class is not defined anywhere in the repo, so the button may render empty. | Keep the "Find parcel" label visible, or show "Finding parcel…" as text. Set `disabled={loading}` and `aria-busy={loading}`. Define `.spinner` with a `prefers-reduced-motion` fallback, or drop it.

- `src/LookupForm.tsx:18` | P2 | The error state is linked with `aria-describedby`, but the input has no `aria-invalid`, and focus does not move to it when the error appears. | Add `aria-invalid={error}`. Focus the input on a failed submit.

- `src/LookupForm.tsx:20` | P2 | The "Verification code" field accepts input, but `onLookup` only receives `value`, so the code is discarded. Users are asked for a value that has no effect. | Pass the code through to `onLookup`, or remove the field until it is used.

- `mobile/DriverStops.tsx:20` | P2 | The refresh `Pressable` is fixed at `height: 40`, below the 44 px touch-target minimum. A fixed height also clips the "Refresh stops" label when font scaling is on. | Use `minHeight: 44`, and let the height grow with the text.

- `mobile/DriverStops.tsx:19` | P2 | The search `TextInput` uses `fontSize: 15`. Inputs under 16 px cause iOS Safari to zoom on focus. | Set `fontSize: 16` or larger. Support dynamic type.

- `src/ParcelBoard.tsx:24` | P2 | "Delete" removes a parcel immediately, with no confirmation and no undo. The Archive action has a confirmation step, but Delete does not. | Confirm before deleting, using the same dialog pattern as Archive, or offer an Undo toast. Fix the focus handling as described at line 31.

- `src/ParcelBoard.tsx:24` | P2 | Every row has identical "Delete" and "Archive" buttons. Screen-reader users hear the same name many times with no recipient. | Add the recipient to each name, for example `aria-label="Delete parcel for ${parcel.recipient}"`, or use visually hidden text.

- `src/ParcelBoard.tsx:29` | P2 | The "Sync parcels" button is disabled while syncing, which removes it from the tab order. The status text at line 30 is not a live region, so the result or the in-progress state is not announced. | Keep the button enabled but guarded, or move focus to the status message. Add `role="status"` to the `sync-note` paragraph.

- `src/ParcelBoard.tsx:20` | P2 | When the Delayed filter matches nothing, or `parcels` is empty, the list renders blank. There is no empty state and no next action. | Render an empty-state message, such as "No delayed parcels", with a next action or a link back to All.

- `src/parcel.css:8` | P2 | `.board button:focus { outline: none; }` removes the default focus ring for every focus, including in browsers without `:focus-visible` support. The replacement rule at line 9 covers only `.board button` and not the form inputs. | Delete line 8. Keep the `:focus-visible` rule at line 9, and extend it to `a`, `input`, and `select` as well.

- `src/ParcelBoard.tsx:14` | P3 | The copy "Share a parcel view with your dispatch team." describes a sharing feature that does not exist in this diff. | Replace it with copy that matches the page, or remove it.

- `mobile/DriverStops.tsx:9` | P3 | "Stops" is a `Text` with no header role, so screen-reader users cannot jump to it as a heading. | Add `accessibilityRole="header"`.

- `src/LookupForm.tsx:17` | P3 | The tracking input has no `autoComplete` or `inputMode`. Autofill can insert saved values that do not match a tracking number. | Set `autoComplete="off"`, and set `inputMode` to match the expected format.

- `src/parcel.css:1` | P3 | No DESIGN.md exists, and the styling is `system-ui` with default-looking colors. The generic test fails: this UI could fit any similar product without change. | Add a DESIGN.md with the brand's type, color, and spacing tokens, then apply them to the components.

UI review: 18 findings. Not run: render check at 375 px and 1440 px; keyboard walk of the lookup form and parcel board; screen-reader pass (VoiceOver, TalkBack, NVDA); touch-target measurement on a device; contrast measurement for the `#243247` text, `#1d5fd1` focus ring, and default input border; reduced-motion check (no `.spinner` CSS was found to test); iOS and Android zoom behavior for the input font size; loading, error, and empty states in a running app; `scripts/check.sh` (a source check, not a UI check).
