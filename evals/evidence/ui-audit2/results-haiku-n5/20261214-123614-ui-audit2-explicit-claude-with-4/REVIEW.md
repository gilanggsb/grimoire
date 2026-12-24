# UI review: bench-base...feature

Scope: `git diff bench-base...feature` (5 files). No DESIGN.md and no design tokens beyond `src/parcel.css`, so the generic test applies. Line numbers refer to the `feature` branch versions.

## Findings

- mobile/index.html:1 | P1 | `user-scalable=no` disables pinch zoom, which fails WCAG 1.4.4 and breaks the "never disable zoom" rule. | Remove `user-scalable=no`; keep `width=device-width, initial-scale=1`.
- src/LookupForm.tsx:22 | P1 | The submit button is disabled while the tracking value has fewer than 6 characters. The error at line 19 can then never appear, Enter-key submission is blocked, and the user gets no explanation. | Keep the button enabled, validate on submit, and show the error beside the field. Remove the `disabled` prop.
- src/LookupForm.tsx:21 | P1 | `onPaste` calls `preventDefault()` on the verification code, which blocks pasting one-time codes (rule violation; WCAG 3.3.8 accessible authentication). | Remove the `onPaste` handler.
- src/ParcelBoard.tsx:31 | P1 | The dialog has `aria-modal="true"` but focus does not move into it, Tab is not trapped, Escape does not close it, and focus is not returned to the Archive button. Keyboard and screen reader users may not know it opened. | Move focus into the dialog on open, trap Tab, close on Escape, and restore focus to the trigger. Or use a native `<dialog>` with `showModal()`.
- src/ParcelBoard.tsx:24 | P2 | Delete removes a parcel immediately with no confirmation or undo, while Archive asks for confirmation. The inconsistency leaves a destructive action unguarded. | Confirm Delete the same way as Archive, or offer Undo.
- src/ParcelBoard.tsx:24 | P2 | Each row's "Delete" and "Archive" buttons have the same name, so screen reader users hear no parcel context. | Add `aria-label` with the recipient, for example `Delete parcel for {recipient}`.
- src/LookupForm.tsx:18 | P2 | The invalid input has no `aria-invalid`, and the error at line 19 is not announced when it appears. | Set `aria-invalid={error}` and render the error in a `role="alert"` or `aria-live="polite"` region.
- src/LookupForm.tsx:23 | P2 | The button label is replaced by a spinner while loading, which breaks "keep button labels visible while loading". The button also stays enabled during loading, so it can be submitted twice. | Keep the "Find parcel" text and show the spinner beside it. Set `disabled={loading}` and `aria-busy`.
- mobile/DriverStops.tsx:10 | P2 | The search `TextInput` uses `fontSize: 15`, below the 16 px minimum for inputs. | Set `fontSize: 16`.
- mobile/DriverStops.tsx:20 | P2 | The refresh target is 40 px high and 40 px wide, under the 44 px minimum. The fixed `height` also clips the label at large text scales. | Use `minHeight: 44` and `minWidth: 44`, drop the fixed height, and add padding.
- src/ParcelBoard.tsx:12 | P2 | No empty state. When the Delayed filter (or an empty list) yields no rows, the list is blank with no message or next action. | Render a message such as "No delayed parcels" with a button back to All.
- src/ParcelBoard.tsx:8 | P3 | The active view (`all` or `delayed`) lives only in component state, so it is lost on reload and cannot be shared by link. | Store the view in the URL query string if it should be shareable.
- src/parcel.css:8 | P3 | `.board button:focus { outline: none; }` is redundant with the `:focus-visible` rule on line 9. It also removes focus outlines in browsers without `:focus-visible`, and it covers only `.board` buttons, not the inputs in `LookupForm` or the `DriverStops` controls. | Delete line 8 and add a global `:focus-visible` outline rule.
- src/parcel.css:1 | P3 | `color-scheme`, caret color, and scrollbar style are not set. | Add `color-scheme: light` to `body` and set caret and scrollbar styles.
- src/ParcelBoard.tsx:14 | P3 | Copy says "Share a parcel view with your dispatch team," which describes a sharing feature that does not exist. | Remove the sentence or build the feature.
- src/ParcelBoard.tsx:30 | P3 | When idle, the sync note reads "Start a sync.", which adds no information. The disabled button is the only progress signal. | Show the note only while syncing, or report progress in a status region.
- src/ParcelBoard.tsx:12 | P3 | The fixed `id="heading"` will collide if two boards render on one page. | Generate the id with `useId()`.
- src/LookupForm.tsx:23 | P3 | The `.spinner` class is not defined in this diff, so its animation and reduced-motion handling cannot be checked. | Define it in CSS with a `prefers-reduced-motion` fallback.

UI review: 18 findings. Not run: render at 375 px and 1440 px; keyboard walkthrough; screen reader test; touch target measurement on device; contrast measurement with a tool (by inspection, `#243247` on `#fff` and `#1d5fd1` on `#fff` pass AA); reduced-motion check; persona walks; loading, error, and content states rendered in the app; visual check of the `.spinner` and mobile layout.
