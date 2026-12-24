# UI review: `feature` vs `bench-base`

Scope: `git diff bench-base...feature` (5 files, +80/-11). No code was changed.
Line numbers refer to the `feature` branch.

Severity: P0 blocker, P1 major (functional or accessibility failure), P2 moderate, P3 minor.

## Findings

### P1

**1. `src/LookupForm.tsx:21`: paste is blocked in the verification code field.**
- Problem: `onPaste={(event) => event.preventDefault()}` stops users from pasting one-time codes. This fails accessible authentication (WCAG 3.3.8) and breaks password-manager paste. It also works against the `autoComplete="one-time-code"` on the same input.
- Fix: Remove the `onPaste` handler.

**2. `src/LookupForm.tsx:7, 10-14, 21`: the verification code is collected but never submitted.**
- Problem: `code` is stored in state, but `submit` only reads `value` and calls `onLookup(value)`. The `Props` type (`onLookup: (value: string) => void`) has no slot for a code. Users can type a code that is silently discarded.
- Fix: Extend `onLookup` to take the code (for example `(tracking: string, code: string) => void`) and pass it from `submit`. Or remove the field until the backend needs it.

**3. `src/ParcelBoard.tsx:31-35`: the confirm dialog is not a usable modal.**
- Problem: The `div` has `role="dialog" aria-modal="true"` but no focus management. Focus does not move into the dialog when it opens, Tab can leave it, Escape does not close it, and focus does not return to the Archive button on close. `aria-modal` promises behavior the markup does not provide.
- Fix: Use the native `<dialog>` element with `showModal()`, which handles focus trapping, Escape, and focus return. Or move focus to the Cancel button on open, handle Escape, and restore focus on close.

**4. `src/parcel.css:8`: `.board button:focus { outline: none; }` removes the focus indicator.**
- Problem: The rule removes the default focus ring for all focus, including mouse focus. Browsers without `:focus-visible` support (older Safari) get no focus indicator at all. The `:focus-visible` rule on line 9 only covers browsers that support it.
- Fix: Delete line 8. Keep the `:focus-visible` outline on line 9, which is enough for keyboard users. (Severity is P1 for keyboard users on older browsers.)

**5. `mobile/index.html:1`: `user-scalable=no` disables pinch zoom.**
- Problem: This blocks zoom for low-vision users and fails WCAG 1.4.4 (Resize Text).
- Fix: Use `<meta name="viewport" content="width=device-width, initial-scale=1" />`. Drop `user-scalable=no` and do not set `maximum-scale`.

### P2

**6. `src/LookupForm.tsx:11, 16, 22`: the validation error can never be shown.**
- Problem: The submit button is `disabled` whenever the trimmed value is under 6 characters. With a disabled default submit button, Enter in the field does not submit the form either. So `setError(true)` on line 11 is unreachable, and "Enter at least 6 characters." never appears. The `noValidate` flag and the `aria-describedby` wiring are also dead.
- Fix: Keep the button enabled and let `submit` set the error message. Or drop the `disabled` check and keep the validation path.

**7. `src/LookupForm.tsx:22-23`: the `loading` state does not block resubmission, and the spinner removes the button's accessible name.**
- Problem: `loading` only swaps the label for a `span`. The button stays enabled, so repeated clicks send duplicate lookups. The `span` carries `aria-label` without a role, which is not reliably announced. The button's accessible name becomes empty while loading.
- Fix: `disabled={loading || value.trim().length < 6}`. Add `aria-busy={loading}`. Keep visible or visually hidden text such as "Searching…" inside the button, and do not rely on `aria-label` on a generic `span`.

**8. `src/ParcelBoard.tsx:24-25`: Delete and Archive buttons have identical names, and Delete has no confirmation.**
- Problem: Every row repeats the same "Delete" and "Archive" names, so screen-reader users cannot tell which parcel an action affects. Delete runs immediately and is irreversible, while Archive asks for confirmation. The two destructive actions behave inconsistently.
- Fix: Add `aria-label={`Delete ${parcel.recipient}`}` (and the same for Archive). Add a confirmation step for Delete, or add undo, to match Archive.

**9. `mobile/DriverStops.tsx:10`: the search `TextInput` does nothing.**
- Problem: It has no `value`, `onChangeText`, or filtering logic. It is uncontrolled and cannot filter stops, so users see a search box that does not work.
- Fix: Add state with `value` and `onChangeText`, and filter the stops list. Or remove the input until the feature exists.

**10. `mobile/DriverStops.tsx:20`: the refresh touch target is too small.**
- Problem: `minWidth: 40` and `height: 40` fall below the 44pt iOS and 48dp Android minimum touch-target guidance. The search input uses `minHeight: 44`, so the two controls are also inconsistent.
- Fix: Use `minWidth: 44, minHeight: 44` (or 48 on Android).

**11. `src/ParcelBoard.tsx:5`: the `open` prop is removed without a visible replacement.**
- Problem: `open: (id: string) => void` is gone, and `remove`, `archive`, and `syncing` are required. Any caller that passes `open` will get a type error, and any caller that omits the new props will break. The repo search found no callers, so the impact depends on code outside this repo.
- Fix: Confirm no external callers depend on `open`. If the removal is intended, call it out in the PR. If not, keep `open` as optional.

**12. `src/LookupForm.tsx:5` and `mobile/DriverStops.tsx:4`: new required props have no callers in the repo.**
- Problem: `loading` (LookupForm) and `onRefresh` (DriverStops) are required. Existing call sites would break at compile time. A repo search found no call sites, so the change may be incomplete or the components may be used elsewhere.
- Fix: Confirm the call sites and update them, or make the new props optional with safe defaults.

### P3

**13. `src/LookupForm.tsx:13`: the untrimmed value is passed to `onLookup`.**
- Problem: Validation uses `value.trim()`, but `onLookup(value)` sends the raw string, so leading and trailing spaces reach the lookup.
- Fix: `onLookup(value.trim())`.

**14. `src/ParcelBoard.tsx:34`: the archive target can go stale.**
- Problem: `archiveId` is held in state. If the parcel is removed while the dialog is open, Confirm still calls `archive(archiveId)` with an id that no longer exists.
- Fix: Close the dialog when the parcel is removed, or look up the parcel before calling `archive`.

**15. `src/ParcelBoard.tsx:12, 30, 32`: static element ids.**
- Problem: `heading`, `sync-note`, and `confirm-title` are fixed strings. Two `ParcelBoard` instances on one page would produce duplicate ids and broken `aria-labelledby` and `aria-describedby` references.
- Fix: Use `useId()` (React 18+) to generate per-instance ids.

**16. `src/ParcelBoard.tsx:14`: placeholder copy.**
- Problem: "Share a parcel view with your dispatch team." describes a sharing feature that does not exist in this diff.
- Fix: Remove the line or replace it with copy that matches the implemented behavior.

**17. `mobile/index.html:1`: the file is a bare `<meta>` tag.**
- Problem: The file has no doctype, `<html>`, or `<head>`. If it is served as a page, browsers will render it in quirks mode and the viewport tag may be ignored or misplaced.
- Fix: Wrap the meta in a full document (`<!doctype html><html><head>…</head></html>`), or confirm this file is only a fragment that gets included elsewhere.
