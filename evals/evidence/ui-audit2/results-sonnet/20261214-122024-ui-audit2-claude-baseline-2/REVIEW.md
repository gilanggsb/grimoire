# UI review: feature vs bench-base

| # | Sev | Location | Problem |
|---|-----|----------|---------|
| 1 | P1 | src/ParcelBoard.tsx:24 | Delete has no confirmation or undo |
| 2 | P1 | src/LookupForm.tsx:21 | Paste blocked on verification code |
| 3 | P1 | mobile/index.html:1 | Viewport disables zoom |
| 4 | P1 | src/ParcelBoard.tsx:31 | Modal dialog has no focus management |
| 5 | P2 | src/LookupForm.tsx:22 | Submit disabled with no explanation; validation is unreachable |
| 6 | P2 | src/LookupForm.tsx:23 | Loading state replaces the label and doesn't block resubmit |
| 7 | P2 | mobile/DriverStops.tsx:20 | Refresh touch target is 40pt |
| 8 | P2 | src/LookupForm.tsx:18-19 | Error is not announced and the input is not marked invalid |
| 9 | P2 | src/ParcelBoard.tsx:29-30 | Sync button is disabled and the status is not announced |
| 10 | P3 | mobile/DriverStops.tsx:10 | Search input is uncontrolled and has no handler |
| 11 | P3 | src/ParcelBoard.tsx:24-25 | Action buttons are not tied to a parcel |
| 12 | P3 | src/parcel.css:7 | Focus override is redundant |
| 13 | P3 | src/ParcelBoard.tsx:14 | Copy promises a share feature that doesn't exist |
| 14 | P3 | src/ParcelBoard.tsx:16-17 | View toggle has no empty state |

## Findings

### 1. P1 `src/ParcelBoard.tsx:24`: Destructive Delete fires immediately
- **Problem:** Archive gets a confirmation dialog, but the more destructive **Delete** calls `remove(parcel.id)` on a single click. It has no confirmation and no undo. It sits right next to Archive, so a mis-tap is easy.
- **Fix:** Route Delete through a confirmation dialog, or add an undo toast. Style it as destructive and separate it from Archive.

### 2. P1 `src/LookupForm.tsx:21`: Paste blocked on the verification code
- **Problem:** `onPaste` calls `preventDefault()`. This breaks password managers, SMS autofill and paste. It is an accessibility and usability anti-pattern (WCAG 3.3.8 Accessible Authentication). `type="text"` with `inputMode="numeric"` is acceptable, but the paste block is not.
- **Fix:** Remove `onPaste`. Keep `autoComplete="one-time-code"`. Add `pattern="[0-9]*"` or a maxLength if needed.

### 3. P1 `mobile/index.html:1`: `user-scalable=no` in the viewport meta
- **Problem:** This disables pinch zoom, which fails WCAG 1.4.4 and hurts low-vision users.
- **Fix:** Use `width=device-width, initial-scale=1`. Do not set `user-scalable=no` or `maximum-scale=1`.

### 4. P1 `src/ParcelBoard.tsx:31`: Modal dialog has no focus management
- **Problem:** `role="dialog" aria-modal="true"` is set, but nothing moves focus into the dialog, traps it, closes on Escape, or restores focus to the Archive button. The background stays reachable by keyboard. The dialog is also rendered inline, not as an overlay, and has no visual styling.
- **Fix:** Use `<dialog>` with `showModal()`, or a dialog library. Focus Cancel on open, trap focus, handle Esc, restore focus on close. Name the parcel in the title, for example "Archive parcel for {recipient}?".

### 5. P2 `src/LookupForm.tsx:22`: Submit is disabled while the form has validation logic
- **Problem:** The button is `disabled` when the value is under 6 characters. Disabled buttons give no reason and can't be focused. The `submit()` check and "Enter at least 6 characters." error can only be reached via Enter in the field, so they are mostly dead UI. The error only appears after a blocked submit attempt.
- **Fix:** Keep the button enabled, validate on submit or blur, and show the error. Alternatively, keep it disabled and show a persistent hint linked with `aria-describedby`.

### 6. P2 `src/LookupForm.tsx:23`: Loading state
- **Problem:** While `loading`, the button text is replaced by a spinner whose `role="status"` sits inside a button. The button's accessible name becomes "Loading" and the original action is lost. Nothing stops a second submit, because `submit()` ignores `loading` and the button isn't disabled for it. `.spinner` has no CSS in the diff, so it renders as an empty span.
- **Fix:** Keep the text ("Finding…"). Set `aria-busy` and ignore submits while `loading`. Add `.spinner` styles, with `prefers-reduced-motion` respected.

### 7. P2 `mobile/DriverStops.tsx:20`: Refresh touch target is too small
- **Problem:** The target is `minWidth: 40, height: 40`, below the 44pt iOS and 48dp Android guidance. The search input uses 44, so the two are inconsistent. There is no `hitSlop`.
- **Fix:** Use `minWidth: 44, minHeight: 44` (48 preferred) or add `hitSlop`. Add `accessibilityLabel` if the text changes.

### 8. P2 `src/LookupForm.tsx:18-19`: Error not announced and field not flagged invalid
- **Problem:** The error `<p>` has no `role="alert"` or live region. The input lacks `aria-invalid`. `aria-describedby` is set, but screen reader users get no announcement, and focus isn't moved to the field on failure.
- **Fix:** Add `aria-invalid={error}` and `role="alert"` on the message. Focus the input after a failed submit.

### 9. P2 `src/ParcelBoard.tsx:29-30`: Sync button is disabled and its status isn't announced
- **Problem:** A disabled button is skipped in the tab order, so `aria-describedby` on it is rarely read. The "Sync already in progress." text changes without a live region. A user won't hear that sync started or finished.
- **Fix:** Use `aria-disabled` and `aria-busy`, put the note in `role="status"`, and show a progress indicator.

### 10. P3 `mobile/DriverStops.tsx:10`: Search input does nothing
- **Problem:** The `TextInput` has no value, `onChangeText` or `placeholder`. It filters nothing, and the focused/disabled styling is minimal. `onRefresh` is also a new required prop, so existing callers break at compile time. Refresh has no loading state.
- **Fix:** Wire the input to state and filtering, or remove it. Add `returnKeyType="search"`. Confirm all callers pass `onRefresh`.

### 11. P3 `src/ParcelBoard.tsx:24-25`: Action buttons are not tied to a parcel
- **Problem:** Every row has identical "Delete" and "Archive" buttons. Screen reader users hear them without context. The list also has no empty state or live count when filtering.
- **Fix:** Add `aria-label={`Delete parcel for ${parcel.recipient}`}` or similar. Add an empty-state message.

### 12. P3 `src/parcel.css:7`: Redundant focus override
- **Problem:** `.board button:focus { outline: none; }` removes the default outline for mouse and programmatic focus. `:focus-visible` restores it, so the net effect is fine in modern browsers. In older browsers without `:focus-visible` support, focus indication is lost entirely. The outline colour `#1d5fd1` is also only checked against a white background. Buttons inside the dark parts of the UI (if any) are not covered.
- **Fix:** Delete the `:focus` rule and rely on `:focus-visible`. Scope it more widely than `.board` (inputs and links are not covered).

### 13. P3 `src/ParcelBoard.tsx:14`: Copy promises a share feature that doesn't exist
- **Problem:** "Share a parcel view with your dispatch team." has no control behind it. The view state is also local and isn't reflected in the URL, so nothing can be shared.
- **Fix:** Remove the copy, or add a share link that encodes the view in the URL.

### 14. P3 `src/ParcelBoard.tsx:16-17`: View toggle semantics
- **Problem:** `aria-pressed` toggle buttons in a `<nav>` are mixed semantics, because `nav` is for navigation links. `view` is a bare string, not a typed union.
- **Fix:** Use a `div role="group"`, or tabs or radios. Type `view` as `"all" | "delayed"`.

## Not flagged
Heading and label wiring, `aria-labelledby` on the section, `noValidate` with custom validation, and `autoComplete="one-time-code"` look correct.
