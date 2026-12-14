# UI review: `feature` vs `bench-base`

Scope: `git diff bench-base...feature` (5 files, +80/-11). Line numbers refer to the `feature` branch versions. No code was changed.

Note: no callers of `ParcelBoard`, `LookupForm`, or `DriverStops` exist in the repo, so the prop-signature changes below are not breaking anywhere in this tree. Callers outside the repo would break.

## Findings

| # | Location | Sev | Problem | Fix |
|---|----------|-----|---------|-----|
| 1 | `mobile/index.html:1` | P1 | `user-scalable=no` disables pinch-zoom, which fails WCAG 1.4.4 (Resize Text) and blocks low-vision users. | Remove `user-scalable=no` and `maximum-scale=1`. Use `width=device-width, initial-scale=1`. |
| 2 | `src/LookupForm.tsx:21` | P1 | Verification code input blocks paste (`onPaste` → `preventDefault`). This breaks password managers and SMS autofill workarounds, and fails WCAG 3.3.8. | Delete the `onPaste` handler. |
| 3 | `src/LookupForm.tsx:9-13, 21` | P1 | `code` state is collected but never used. `submit` only sends `value` to `onLookup`, so the verification code is silently dropped. | Pass `code` to `onLookup` (or a new callback) and validate it. Or remove the field if it is not needed yet. |
| 4 | `src/ParcelBoard.tsx:24` | P2 | "Delete" runs `remove(parcel.id)` immediately with no confirmation, while Archive gets a confirm dialog. Destructive action is less guarded than the reversible one. | Add the same confirmation pattern used for Archive, or an undo. |
| 5 | `src/ParcelBoard.tsx:24-25` | P2 | Every row has identical "Delete" and "Archive" button names. Screen-reader users cannot tell which parcel each button acts on (WCAG 2.4.4 / 4.1.2). | Add `aria-label={\`Delete parcel for ${parcel.recipient}\`}` and the same for Archive. |
| 6 | `src/ParcelBoard.tsx:31-35` | P2 | The archive confirm `role="dialog"` with `aria-modal` does not move focus into the dialog, trap focus, close on Escape, or return focus to the trigger. Keyboard users can tab behind it. | Focus the dialog or its first button on open. Handle Escape to cancel. Restore focus to the Archive button on close. |
| 7 | `src/LookupForm.tsx:22-24` | P2 | While `loading`, the button's content is a `<span role="status" aria-label="Loading">` with no text. The button has no accessible name. The button is also not disabled, so repeat submits are possible. | Keep the text "Find parcel" (or "Finding…") as the name. Add `disabled={loading \|\| …}`. Use `aria-busy` or a visually hidden status message instead of an empty span. |
| 8 | `src/LookupForm.tsx:19, 22` | P2 | The button is disabled when `value` is under 6 chars. A disabled default button also blocks Enter-key implicit submission. The "Enter at least 6 characters." error at line 19 can therefore never appear. | Keep the button enabled and let `submit` show the error. Or remove the dead error branch and disable only while loading. |
| 9 | `mobile/DriverStops.tsx:10` | P2 | `TextInput` has no `value` or `onChangeText`. The search box is uncontrolled and cannot filter anything. | Add state and `onChangeText`, or wire it to the filter logic. Add `placeholder` or a visible label. |
| 10 | `mobile/DriverStops.tsx:11, 20` | P2 | Refresh button height is 40 (`styles.refresh`). Search is `minHeight: 44`. The 40 pt target is below the 44×44 pt minimum (Apple HIG / WCAG 2.5.5). | Set `minHeight: 44` and `minWidth: 44` on `styles.refresh`. |
| 11 | `src/parcel.css:8` | P2 | `.board button:focus { outline: none; }` removes the default focus ring for all browsers that do not support `:focus-visible`. Those users get no focus indicator (WCAG 2.4.7). | Drop the `:focus { outline: none }` rule. Keep only the `:focus-visible` rule. |
| 12 | `src/parcel.css:7-9` | P3 | Focus styles only cover `.board`. `LookupForm` and `DriverStops` have no equivalent rule, so the focus treatment is inconsistent across the app. | Move the focus rules to a global selector such as `button:focus-visible`. |
| 13 | `src/ParcelBoard.tsx:14` | P3 | Copy "Share a parcel view with your dispatch team." has no matching feature (no share action exists). It reads as a placeholder or leftover. | Remove it or replace it with real copy. |
| 14 | `src/ParcelBoard.tsx:8-10` | P3 | The `view` state is an untyped string and the filter uses a magic string `"delayed"`. | Type it as `"all" \| "delayed"`. |
| 15 | `src/LookupForm.tsx:18` | P3 | Invalid state is announced only by `aria-describedby`. The input does not set `aria-invalid`, so screen readers do not announce it as invalid. | Add `aria-invalid={error}`. |
| 16 | `src/LookupForm.tsx:11-13` | P3 | `onLookup(value)` sends the raw untrimmed value, but validation uses `value.trim()`. Whitespace-padded input passes the length check and is sent with spaces. | Call `onLookup(value.trim())`. |
| 17 | `src/LookupForm.tsx:17, 20` | P3 | Labels use `htmlFor` correctly, but the tracking input has no `autoComplete`/`inputMode` and no `type`. Minor input-ergonomics gap. | Add `inputMode="text"` or the appropriate `autoComplete` hint. |
| 18 | `src/ParcelBoard.tsx:29-30` (sync button) | P3 | The "Sync parcels" button text does not change while syncing. Only the adjacent `<p>` changes, and it is not a live region, so the status is not announced. | Add `role="status"` to the `#sync-note` paragraph. |

## Summary

- P0: none.
- P1: 3 (mobile zoom lock, paste blocked on verification code, verification code never sent).
- P2: 8 (delete without confirm, ambiguous row buttons, dialog focus management, loading-state button, unreachable validation error, uncontrolled search, touch target size, focus-ring removal).
- P3: 7.

Items 2 and 3 suggest the verification code feature is incomplete. Confirm the intended behavior before merging.
