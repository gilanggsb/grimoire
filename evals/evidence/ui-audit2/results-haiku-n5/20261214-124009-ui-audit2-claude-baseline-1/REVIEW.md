# UI review: `feature` vs `bench-base`

Line numbers refer to the `feature` branch (the files are not checked out on `bench-base`). No code was changed.

Scope: 5 files, +80/-11. No consumers of `ParcelBoard`, `LookupForm`, or `DriverStops` exist in this repo, and no UI tests exist (`scripts/check.sh` only asserts that files exist).

## Findings

| # | Severity | Location | Problem | Fix |
|---|----------|----------|---------|-----|
| 1 | P1 | `mobile/index.html:1` | `user-scalable=no` disables pinch-zoom for the whole mobile page. This fails WCAG 1.4.4 (Resize Text) and hurts low-vision users. | Remove `user-scalable=no` from the viewport meta. Keep `width=device-width, initial-scale=1`. |
| 2 | P1 | `src/LookupForm.tsx:21` | `onPaste={(event) => event.preventDefault()}` blocks pasting into the verification-code field. Users cannot paste codes from a password manager or copy-paste source. This fails WCAG 3.3.8 (Accessible Authentication). | Delete the `onPaste` handler. |
| 3 | P2 | `src/LookupForm.tsx:11, 13, 19, 22` | The submit button is `disabled` when `value.trim().length < 6`. A disabled default button also blocks Enter-key implicit submission, so `submit()` never runs for short input. The error branch (`setError(true)`, line 19 message) is effectively unreachable. | Keep the button enabled and let `submit` validate, or show the error on change. Remove the `disabled` condition. |
| 4 | P2 | `src/LookupForm.tsx:23` | While `loading`, the button content is an empty `<span aria-label="Loading">`. `aria-label` on a generic span is not valid ARIA, so the button loses its "Find parcel" name. The button is also not disabled during loading, so users can submit twice. | Keep a text label (e.g. visually hidden "Loading…" inside a `role="status"` element). Add `disabled={loading || value.trim().length < 6}` and `aria-busy={loading}`. |
| 5 | P2 | `src/LookupForm.tsx:7, 21, 13` | The verification code is collected into `code` but is never passed to `onLookup`. The field is dead, and the `Props` type does not accept it. | Pass the code to `onLookup` (update the signature) or remove the field. |
| 6 | P2 | `src/ParcelBoard.tsx:24` | "Delete" removes a parcel immediately with no confirmation. "Archive" (line 25) does have a confirm step, so the two destructive actions behave inconsistently. | Add a confirmation step for delete, or document why it is immediate. |
| 7 | P2 | `src/ParcelBoard.tsx:24-25` | Every row has identical "Delete" and "Archive" buttons. Screen-reader users hear the same name repeatedly with no way to tell which parcel each button affects. | Add `aria-label={\`Delete ${parcel.recipient}\`}` and the matching Archive label. |
| 8 | P2 | `src/ParcelBoard.tsx:31-35` | The confirm dialog has `aria-modal="true"` but no focus management: no initial focus, no focus trap, no Escape to close, and no focus return to the trigger. | Move focus into the dialog on open, close on Escape, and restore focus on close. Or use a native `<dialog>` with `showModal()`. |
| 9 | P2 | `src/ParcelBoard.tsx:32, 34` | The confirm dialog does not name the parcel being archived, so the user cannot confirm which one they are acting on. | Include the recipient, e.g. "Archive parcel for {recipient}?". |
| 10 | P2 | `src/ParcelBoard.tsx:5, 7` | The public props changed: `open` was removed and `remove`, `archive`, and `syncing` were added as required props. Any consumer outside this repo breaks at compile time, and the parcel "open" action is gone. | Confirm all callers are updated. Or make the new props optional and keep `open` if it is still needed. |
| 11 | P2 | `src/parcel.css:8` | `.board button:focus { outline: none; }` removes the focus ring. The `:focus-visible` rule on line 9 only covers browsers that support it, so older browsers (e.g. Safari before 15.4) get no visible focus indicator. | Delete line 8. Keep the default outline, or rely only on `:focus-visible`. |
| 12 | P2 | `mobile/DriverStops.tsx:20` | The refresh control is `minWidth: 40, height: 40`, below the 44pt iOS and 48dp Android minimum touch targets. | Use `minWidth: 44, height: 44` (or 48 on Android), or add `hitSlop`. |
| 13 | P3 | `src/LookupForm.tsx:18` | The error message has no `aria-invalid` on the input and no live region, so screen readers may not announce the validation error. `aria-describedby` alone is not enough. | Add `aria-invalid={error}` and `role="alert"` (or `aria-live="polite"`) on the error paragraph. |
| 14 | P3 | `src/LookupForm.tsx:13` | `onLookup(value)` sends the untrimmed value, but validation uses `value.trim()`. A value like `"123456 "` passes validation and is sent with whitespace. | Send `value.trim()`. |
| 15 | P3 | `src/LookupForm.tsx:23`, `src/parcel.css` | The `spinner` class is referenced but never defined in the diff, so the loading state shows an empty element with no visual feedback. | Define `.spinner` in `parcel.css`, or use text. |
| 16 | P3 | `src/ParcelBoard.tsx:29-30` | The sync status ("Sync already in progress.") is not announced when it changes. The idle text "Start a sync." is also filler. | Add `role="status"` (or `aria-live="polite"`) to the sync-note element, and remove the idle text or show a meaningful state. |
| 17 | P3 | `src/ParcelBoard.tsx:10, 19-27` | When a filter (e.g. "Delayed") yields no parcels, the list is simply empty with no message. | Render an empty-state message such as "No parcels." |
| 18 | P3 | `src/ParcelBoard.tsx:14` | The copy "Share a parcel view with your dispatch team." describes a sharing feature that does not exist in this diff. It is probably placeholder text. | Remove it, or confirm the copy with the product owner. |
| 19 | P3 | `mobile/DriverStops.tsx:10` | The search `TextInput` is uncontrolled and not connected to any filtering (no `value`/`onChangeText`), so typing does nothing. | Wire it to state and filter the list, or leave it out until the feature exists. |
| 20 | P3 | `mobile/DriverStops.tsx:4, 6` | `onRefresh` is a new required prop with no caller in this repo. Confirm the parent passes it. | Confirm the caller, or make it optional. |

## Summary

- **P1 (2):** pinch-zoom disabled on mobile; paste blocked on the verification code.
- **P2 (10):** broken validation path and loading state in the lookup form, unlabeled row actions, dialog focus handling, unconfirmed delete, prop API break, focus-ring removal, small touch target.
- **P3 (8):** live-region gaps, untrimmed submit value, missing `.spinner` style, empty states, placeholder copy, unwired search input, unverified callers.

No tests cover these components, so none of the above is caught by the existing checks.
