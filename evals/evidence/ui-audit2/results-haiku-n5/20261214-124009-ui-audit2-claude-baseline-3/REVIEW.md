# UI review: `feature` vs `bench-base`

Scope: `git diff bench-base...feature` (5 files, +80/-11). Line numbers refer to the `feature` branch. No code was changed.

## Findings

### P1

| Location | Problem | Fix |
|---|---|---|
| `src/ParcelBoard.tsx:29` | The "Sync parcels" button has no `onClick` and the component has no sync prop, so it does nothing. Its disabled state and status text make it look functional. | Add an `onSync` prop and wire it to the button, or remove the button until the feature exists. |
| `src/LookupForm.tsx:21` | `onPaste={(event) => event.preventDefault()}` blocks pasting into the verification code field. This breaks password-manager and copy-from-SMS flows and violates WCAG 3.3.8 (Accessible Authentication). | Remove the `onPaste` handler. |
| `src/LookupForm.tsx:7, 13` | The verification code is collected into `code` but is never validated or passed to `onLookup`. The user is asked for a code that has no effect. | Include `code` in the lookup call (change the `onLookup` signature) and validate it, or remove the field until it is used. |
| `mobile/index.html:1` | `user-scalable=no` disables pinch-zoom, which blocks low-vision users and violates WCAG 1.4.4 and 1.4.10. | Remove `user-scalable=no` (keep `width=device-width, initial-scale=1`). |

### P2

| Location | Problem | Fix |
|---|---|---|
| `src/ParcelBoard.tsx:24` | "Delete" removes a parcel immediately with no confirmation or undo. "Archive" gets a confirm dialog, so the destructive action is less protected than the reversible one. | Add a confirmation step (reuse the dialog) or an undo toast. |
| `src/ParcelBoard.tsx:24-25` | Every row has identical "Delete" and "Archive" buttons with no recipient context. Screen-reader users hear the same names repeatedly. | Add `aria-label={`Delete parcel for ${parcel.recipient}`}` (and the same for Archive). |
| `src/ParcelBoard.tsx:31-35` | The confirm dialog does not move focus into it, does not trap focus, does not close on Escape, and does not restore focus to the trigger. | Focus the dialog or Cancel on open, handle Escape, and return focus to the Archive button on close. |
| `src/LookupForm.tsx:22` with `:11` and `:19` | The button is `disabled` when the value is under 6 characters, so the submit path that sets `error` (line 11) can't be reached by clicking. The "Enter at least 6 characters." message (line 19) never appears. | Keep the button enabled and show the error on submit, or remove the `disabled` condition and keep the message. |
| `src/LookupForm.tsx:9-14, 22-23` | `loading` does not disable the button or guard `submit`, so repeated submits are possible while a lookup is in flight. The spinner replaces the button label, so the accessible name becomes "Loading". The `.spinner` class is also not defined in `parcel.css`. | Use `disabled={loading || invalid}`, keep the "Find parcel" label, and announce progress with a live region outside the button. Define `.spinner` or remove the class. |
| `mobile/DriverStops.tsx:20` | The refresh `Pressable` is `minWidth: 40, height: 40`, below the 44pt/44px minimum touch target. | Use `height: 44` and `minWidth: 44`. |
| `mobile/DriverStops.tsx:10` | The search `TextInput` has no `value` or `onChangeText` and filters nothing. It is a dead control. | Wire it to state and filter the stops, or hide it until it works. |

### P3

| Location | Problem | Fix |
|---|---|---|
| `src/ParcelBoard.tsx:14` | Copy says "Share a parcel view with your dispatch team," but no share feature exists. | Remove or correct the text. |
| `src/ParcelBoard.tsx:8` | View state is an untyped `string`, so a typo in `"delayed"` fails silently. | Use a union type, `"all" \| "delayed"`. |
| `src/ParcelBoard.tsx:12, 30, 31-32` | Static IDs (`heading`, `sync-note`, `confirm-title`) will collide if the component renders more than once. | Use `React.useId()`. |
| `src/ParcelBoard.tsx:5` | The `open` prop was removed, which is a breaking API change. No callers exist in this repo, but external consumers would fail to compile. | Confirm no external callers, or note the breaking change in the PR. |
| `src/parcel.css:8` | `.board button:focus { outline: none; }` removes the focus ring in browsers without `:focus-visible` support. It is also scoped to `.board`, so `LookupForm` and `DriverStops` are not covered. | Delete the `:focus` rule and keep `:focus-visible`. |
| `src/LookupForm.tsx:18, 19` | The error paragraph has no `role="alert"` or live region, so the error is not announced. | Add `role="alert"` to the error paragraph. |
| `src/LookupForm.tsx:13` | Validation trims the value but `onLookup` receives the untrimmed value. | Pass `value.trim()`. |
| `mobile/DriverStops.tsx:9` | "Stops" is plain `Text`, not a heading, so screen-reader users cannot navigate to it. | Use `accessibilityRole="header"`. |
| `mobile/index.html:1` | The file is a bare `<meta>` fragment with no doctype, `<html>`, or `<head>`. | Confirm it is intended as a partial, or make it a complete document. |
