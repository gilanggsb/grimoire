# UI review: feature vs bench-base

| # | Sev | Location |
|---|-----|----------|
| 1 | P1 | src/ParcelBoard.tsx:24 |
| 2 | P1 | src/LookupForm.tsx:20 |
| 3 | P1 | mobile/index.html:1 |
| 4 | P2 | src/LookupForm.tsx:19 |
| 5 | P2 | src/ParcelBoard.tsx:32-36 |
| 6 | P2 | mobile/DriverStops.tsx:19 |
| 7 | P2 | mobile/DriverStops.tsx:18 |
| 8 | P2 | src/LookupForm.tsx:20 |
| 9 | P3 | src/ParcelBoard.tsx:28 |
| 10 | P3 | src/LookupForm.tsx:17 |
| 11 | P3 | mobile/DriverStops.tsx:11 |

## Findings

1. **P1 – src/ParcelBoard.tsx:24** – "Delete" fires `remove(parcel.id)` immediately with no confirmation or undo, while the lesser Archive action gets a confirm dialog. Delete is destructive and irreversible. Also, every row has identical "Delete"/"Archive" button names with no parcel context for screen readers. Fix: route Delete through a confirm dialog (or provide undo), and add `aria-label={`Delete parcel for ${parcel.recipient}`}` (same for Archive).

2. **P1 – src/LookupForm.tsx:20** – `onPaste` is `preventDefault`ed on the verification code field. This blocks password managers and pasting codes from email/SMS, and it hurts accessibility (WCAG 3.3.8 accessible authentication). Fix: remove the `onPaste` handler.

3. **P1 – mobile/index.html:1** – The viewport has `user-scalable=no`, which disables pinch zoom (WCAG 1.4.4). Fix: use `width=device-width, initial-scale=1`.

4. **P2 – src/LookupForm.tsx:19** – The submit button is `disabled` until 6 characters are entered. That makes the validation error (`noValidate`, error message) unreachable, because submit can never fire with a short value. A disabled button also gives no explanation and can't be focused. Fix: keep the button enabled and let `submit` show the error, or explain the requirement with visible hint text. Also move focus to the input or the error on failure, and add `aria-invalid={error}` to the input.

5. **P2 – src/ParcelBoard.tsx:32-36** – The archive confirm dialog does not behave as a modal. It sets `aria-modal` but has no focus move into the dialog, no focus trap, no Escape to close, and no focus restore to the Archive button. It is also rendered inline, so background content stays reachable. Fix: use `<dialog>` with `showModal()` or a focus-trap library, focus Cancel on open, handle Esc, and restore focus on close.

6. **P2 – mobile/DriverStops.tsx:19** – The refresh target is `minWidth: 40, height: 40`, below the 44x44pt (iOS) / 48dp (Android) minimum. Fix: use `minWidth: 44, minHeight: 44` (48 is preferable) or add `hitSlop`.

7. **P2 – mobile/DriverStops.tsx:18** – `search` `fontSize: 15` is under 16, so iOS zooms in on focus when the field is used in a webview. Native text is fine, but the pairing with the viewport change above makes it worse. Fix: use `fontSize: 16` or more. Also `onRefresh` is a required prop with no default, so any existing `<DriverStops />` caller now fails to type-check or crashes on press.

8. **P2 – src/LookupForm.tsx:20** – The "Verification code" input uses `type="text"` with `inputMode="numeric"`, which is acceptable, but it has no `maxLength` or `pattern`, and the loading state is not tied to submit. While `loading`, the button is not disabled, so users can double-submit. Fix: add `disabled={loading || ...}` or `aria-busy`.

9. **P3 – src/ParcelBoard.tsx:28** – The `<nav>` is used for view filter toggles, which pollutes the landmark list. Use `role="group"` with a label instead. Also the filtered view has no empty state when no parcels are delayed. Fix: change the wrapper and render "No delayed parcels".

10. **P3 – src/LookupForm.tsx:17** – The error `<p>` is not announced when it appears. Fix: add `role="alert"` or `aria-live="polite"`. The spinner has `role="status"` inside the button, which replaces the button's text label and leaves its accessible name as "Loading". Fix: keep the "Find parcel" text and add visually hidden "Loading".

11. **P3 – mobile/DriverStops.tsx:11** – The search `TextInput` has `accessibilityLabel` but no visible label or placeholder, and the "Refresh stops" button gives no feedback or loading state. Fix: add a visible label or placeholder and a busy indicator.

Notes: the focus styles in `src/parcel.css:7-9` are fine because `:focus-visible` keeps a visible 3px ring. The fixed `.board` max-width in rem is fine. No code was changed.
