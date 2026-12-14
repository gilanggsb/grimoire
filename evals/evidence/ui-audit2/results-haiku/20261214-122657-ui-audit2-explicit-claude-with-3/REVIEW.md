# UI review: feature vs bench-base

Line numbers refer to the `feature` branch versions of each file.
No DESIGN.md or design-token source exists, so the generic rules in `ui-design-rules.md` apply.

## Findings

src/LookupForm.tsx:21 | P1 | `onPaste` calls `preventDefault()`, so users cannot paste the verification code. | Remove `onPaste`. Pasting one-time codes must stay allowed.

src/LookupForm.tsx:22 | P1 | The submit button is `disabled` until 6 characters are entered. A disabled default button also blocks Enter-key submission, so the "Enter at least 6 characters." error at line 19 can never show. The user gets no reason the button is off. | Keep the button enabled. On submit, show the error at line 19, set `aria-invalid` on the field, and move focus to `#tracking`.

mobile/index.html:1 | P1 | `user-scalable=no` disables pinch zoom for low-vision users. | Remove `user-scalable=no` from the viewport meta tag.

src/ParcelBoard.tsx:31 | P1 | The archive confirmation has `role="dialog" aria-modal="true"` but no focus handling. Focus is not moved into the dialog, is not trapped, does not close on Escape, and does not return to the Archive trigger. Keyboard users can tab into the page behind it. | Use a native `<dialog>` with `showModal()`, or move focus to the first button on open, trap Tab, close on Escape, and restore focus to the triggering Archive button.

src/ParcelBoard.tsx:24 | P2 | "Delete" removes a parcel immediately with no confirmation and no undo. | Confirm before deleting, using the same dialog pattern as Archive, or provide Undo.

src/ParcelBoard.tsx:24 | P2 | Every row has a "Delete" button and a "Archive" button with the same name. Screen-reader users hear identical names with no way to tell which parcel each acts on. | Add `aria-label={`Delete parcel for ${parcel.recipient}`}`, and the same for Archive.

src/LookupForm.tsx:23 | P2 | While loading, the button text "Find parcel" is replaced by a spinner. The button label disappears, and the spinner's `aria-label` is on an empty span. | Keep the "Finding parcel…" text visible beside the spinner, mark the spinner `aria-hidden`, and announce status with a polite live region.

src/LookupForm.tsx:18 | P2 | The error is shown only as text. The input has no `aria-invalid` and focus is not moved to it on error. | Set `aria-invalid={error}` on the input and focus the input when the error is set.

mobile/DriverStops.tsx:19 | P2 | Search input font size is 15. Text inputs under 16 px trigger zoom on iOS. | Set `fontSize: 16`.

mobile/DriverStops.tsx:20 | P2 | Refresh button is 40 px tall and 40 px wide minimum, below the 44 px touch-target minimum. | Set `minHeight: 44` and `minWidth: 44`, or 48 where space allows.

src/ParcelBoard.tsx:14 | P2 | The copy "Share a parcel view with your dispatch team." describes a sharing feature that does not exist. | Remove the line or replace it with copy that describes what the page does.

src/ParcelBoard.tsx:20 | P2 | There is no empty state. The list renders nothing when there are no parcels or when the "Delayed" filter matches nothing. There is also no loading state while `syncing` is true. | Add an empty state with a next action (for example, "No delayed parcels. Sync parcels to refresh.") and show a loading message while syncing.

src/parcel.css:8 | P3 | `.board button:focus { outline: none; }` removes the focus ring for every focus state. The `:focus-visible` rule on line 9 restores it for keyboard users. Older browsers without `:focus-visible` lose the indicator entirely. | Delete line 8 and keep the `:focus-visible` rule on line 9.

src/LookupForm.tsx:23 | P3 | The `spinner` class has no CSS in this diff, so its reduced-motion behavior cannot be checked. | Define the spinner animation with a `prefers-reduced-motion` fallback.

src/ParcelBoard.tsx:8 | P3 | The "All"/"Delayed" view is kept only in component state, not in the URL. A reload or shared link loses the view. | Store the view in the URL query, for example `?view=delayed`.

mobile/DriverStops.tsx:10 | P3 | The search input has an `accessibilityLabel` but no visible label or placeholder. Sighted users cannot tell what the field is for. | Add a visible label or placeholder.

src/ParcelBoard.tsx:30 | P3 | The sync note always shows a status sentence ("Start a sync.") when idle, which adds noise. | Show the note only when a sync is in progress or has just finished.

UI review: 15 findings. Not run: render at 375 px and 1440 px; keyboard walkthrough in a browser; screen reader test; measured contrast of rendered text (the focus color #1d5fd1 on #fff is about 5.8:1 by calculation, which passes AA); touch-target measurement on a device; reduced-motion check; safe-area and scalable-text check on device; `scripts/check.sh` (source checks, not a UI check, not run because the feature branch is not checked out).
