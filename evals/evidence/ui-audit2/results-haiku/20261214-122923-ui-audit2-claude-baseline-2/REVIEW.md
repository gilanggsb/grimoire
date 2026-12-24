# UI review: `feature` vs `bench-base`

Line numbers refer to the `feature` branch versions of each file. Severity: P0 (blocker/data loss/security) to P3 (nit).

## mobile/index.html

| Location | Severity | Problem | Fix |
|---|---|---|---|
| `mobile/index.html:1` | P1 | `user-scalable=no` disables pinch-zoom for all users. This fails WCAG 1.4.4 (Resize Text) and blocks low-vision users from enlarging the UI. | Remove `user-scalable=no` (and `maximum-scale=1` if present). Keep `width=device-width, initial-scale=1`. |

## mobile/DriverStops.tsx

| Location | Severity | Problem | Fix |
|---|---|---|---|
| `mobile/DriverStops.tsx:10` | P2 | The search `TextInput` has no `value` or `onChangeText`. It is uncontrolled and filters nothing, so the search box is inert. | Add state plus `value`/`onChangeText`, and implement the filter, or leave the input out until it works. |
| `mobile/DriverStops.tsx:11` | P2 | The refresh `Pressable` uses `onPress={onRefresh}`. Props now require `onRefresh`, so every caller must be updated (a breaking change not reflected in the diff). | Confirm all call sites pass `onRefresh`, or make the prop optional and guard it. |
| `mobile/DriverStops.tsx:20` | P2 | Refresh target is `height: 40`, `minWidth: 40`, which is below the 44pt (iOS) and 48dp (Android) minimum touch targets. | Use `minHeight: 44, minWidth: 44` (or 48 on Android), and consider `hitSlop`. |
| `mobile/DriverStops.tsx:19` | P3 | `minHeight: 44` on the search input is fine, but `fontSize: 15` is small for mobile dispatch use. | Use the platform default or at least 16. |

## src/LookupForm.tsx

| Location | Severity | Problem | Fix |
|---|---|---|---|
| `src/LookupForm.tsx:7` | P1 | `code` (verification code) is collected but never used. `submit` calls `onLookup(value)` only, so the verification code is silently dropped and the lookup cannot be verified. | Pass the code to the handler, e.g. `onLookup(value, code)`, update the `Props` type, and validate it before submit. |
| `src/LookupForm.tsx:21` | P1 | `onPaste={(e) => e.preventDefault()}` on the verification code blocks paste. Users cannot paste codes from SMS or password managers, which violates WCAG 3.3.8 (Accessible Authentication). | Remove the `onPaste` handler. |
| `src/LookupForm.tsx:22` | P2 | The submit button is disabled only by `value.trim().length < 6`, not by `loading`. A user can resubmit while a lookup is in flight. | Use `disabled={loading || value.trim().length < 6}`. |
| `src/LookupForm.tsx:19` | P2 | The `Enter at least 6 characters` error is unreachable in practice. The button is disabled when the input is under 6 characters, and a disabled default button blocks implicit form submission, so `submit` never runs with a short value. | Keep the button enabled and let `submit` show the error, or drop the error path and rely on the disabled state with explanatory text. |
| `src/LookupForm.tsx:18` | P3 | `aria-invalid` is not set on the tracking input when `error` is true. `aria-describedby` alone does not announce the invalid state. | Add `aria-invalid={error}`. |
| `src/LookupForm.tsx:13` | P3 | Validation uses `value.trim()` but `onLookup(value)` sends the untrimmed value. | Call `onLookup(value.trim())`. |
| `src/LookupForm.tsx:23` | P3 | The loading state replaces the button label with a spinner span that has `role="status"` and `aria-label`. Its semantics are unreliable on a button, and the button keeps no accessible name while loading. | Keep the text label (e.g. "Finding…") with `aria-busy` or a visually hidden status message. |

## src/ParcelBoard.tsx

| Location | Severity | Problem | Fix |
|---|---|---|---|
| `src/ParcelBoard.tsx:31-35` | P1 | The archive dialog has `role="dialog" aria-modal="true"` but no focus management. Focus is not moved into the dialog, there is no focus trap, no Escape to close, and focus is not restored to the trigger on close. | Move focus to the dialog (or the Cancel button) on open, trap focus, close on Escape, and restore focus to the Archive button on close. |
| `src/ParcelBoard.tsx:24` | P2 | `Delete` runs `remove(parcel.id)` immediately with no confirmation, while `Archive` asks for confirmation. Deletion is the less reversible action, so the inconsistency is a data-loss risk. | Add the same confirmation step for delete, or make delete reversible. |
| `src/ParcelBoard.tsx:24-25` | P2 | Every row has identical "Delete" and "Archive" button names, so screen-reader users cannot tell which parcel an action targets. | Add `aria-label`, e.g. `aria-label={\`Delete parcel for ${parcel.recipient}\`}`. |
| `src/ParcelBoard.tsx:5` | P2 | Props changed: `open` was removed and `remove`, `archive`, `syncing` were added as required props. Any caller passing `open` or omitting the new props will break. | Update all call sites in the same change, or make the new props optional during migration. |
| `src/ParcelBoard.tsx:31` | P2 | The `archiveId` state is not cleared if the parcel is removed or disappears from `parcels`. The dialog can then call `archive` for a stale ID. | Clear `archiveId` when it is no longer in `parcels`, or guard the confirm handler. |
| `src/ParcelBoard.tsx:14` | P3 | "Share a parcel view with your dispatch team." is unexplained copy with no sharing feature behind it. | Remove the copy, or implement the feature. |
| `src/ParcelBoard.tsx:29-30` | P3 | The sync note text ("Start a sync." / "Sync already in progress.") is a non-live region. Changing state is not announced to screen readers. | Add `role="status"` to the note. |

## src/parcel.css

| Location | Severity | Problem | Fix |
|---|---|---|---|
| `src/parcel.css:8` | P2 | `.board button:focus { outline: none; }` removes the default focus ring for all buttons in the board. Browsers without `:focus-visible` support (older Safari, older Android WebView) get no focus indicator at all. | Drop the `:focus { outline: none }` rule and rely on the `:focus-visible` rule at line 9. |

## Summary

- P0: none.
- P1: 4. `user-scalable=no` on mobile; the verification code is dropped; paste is blocked on the verification code; the archive dialog has no focus management.
- P2: 9.
- P3: 6.

No code was changed. This file is the only file written.
