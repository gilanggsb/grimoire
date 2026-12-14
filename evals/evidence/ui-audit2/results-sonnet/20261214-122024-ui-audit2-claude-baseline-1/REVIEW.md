# UI Review: feature vs bench-base

Line numbers refer to the files on branch `feature`.

## P1

### mobile/index.html:1 — P1
**Problem:** The viewport meta has `user-scalable=no`. This blocks pinch-zoom, which fails WCAG 1.4.4 (Resize Text) and hurts low-vision users.
**Fix:** Use `width=device-width, initial-scale=1`. Don't set `user-scalable=no` or `maximum-scale=1`.

### src/LookupForm.tsx:21 — P1
**Problem:** The verification code input has `onPaste={(e) => e.preventDefault()}`. This blocks pasting from password managers, SMS autofill and assistive tech. It fails WCAG 3.3.8 (Accessible Authentication).
**Fix:** Remove the `onPaste` handler.

### src/ParcelBoard.tsx:25 — P1
**Problem:** "Delete" calls `remove(parcel.id)` immediately, with no confirmation or undo. "Archive" has a confirm dialog, so the two are inconsistent. Deleting is also the more destructive action.
**Fix:** Use the same confirm dialog for delete, or add an undo toast. Name the button per item, e.g. `aria-label={`Delete parcel for ${parcel.recipient}`}`.

### src/ParcelBoard.tsx:31-35 — P1
**Problem:** The `role="dialog" aria-modal="true"` element has no focus management. Focus doesn't move into it on open and isn't trapped. Escape doesn't close it, and focus isn't restored to the Archive button on close. Content behind it stays interactive for keyboard users.
**Fix:** Focus the first control or the dialog on open. Trap Tab and close on Escape. Restore focus to the trigger on close. Alternatively use `<dialog>` with `showModal()`, or a library such as Radix or React Aria. Make the rest of the page inert.

## P2

### src/LookupForm.tsx:23 — P2
**Problem:** The submit button is `disabled` until the input has 6 or more characters. This makes the validation branch in `submit` (lines 11-12) and the error message at line 18 unreachable through the UI. Keyboard and screen-reader users get no explanation of why the button is disabled.
**Fix:** Leave the button enabled and rely on the inline validation. Add `aria-invalid={error}` to the input. If you keep it disabled, add a visible hint of the 6-character requirement.

### src/LookupForm.tsx:18 — P2
**Problem:** The error text is not announced when it appears. It has no `role="alert"` or live region, and focus isn't moved to the invalid field. The input also has no `aria-invalid`.
**Fix:** Add `role="alert"` to the error `<p>`, set `aria-invalid={error}` on the input, and focus the input on a failed submit.

### src/LookupForm.tsx:24 — P2
**Problem:** While `loading`, the button's text is replaced by a spinner with `aria-label="Loading"`, so it loses its accessible name "Find parcel". `role="status"` inside a button is also an odd pattern. The button isn't disabled or `aria-busy`, so double-submits are possible. `loading` also isn't used in `submit`.
**Fix:** Keep the text, e.g. `<span aria-hidden className="spinner"/> Find parcel`. Set `aria-busy={loading}` and `disabled={loading || …}`, and guard `submit` with `if (loading) return`. Add a visually hidden status message ("Searching…").

### src/LookupForm.tsx:21 — P2
**Problem:** The code input is `type="text"` with `inputMode="numeric"` and no `pattern` or length limit. Mobile browsers will show a numeric keypad, but nothing is validated. The `code` state is never passed to `onLookup` or validated, so the field has no effect.
**Fix:** Wire `code` into the lookup or remove the field. Add `pattern="[0-9]*"` and `maxLength`.

### mobile/DriverStops.tsx:19 — P2
**Problem:** The Refresh touch target is `minWidth: 40, height: 40`. This is below the 44x44pt iOS and 48dp Android minimum. The search input uses `minHeight: 44`, so the two are inconsistent.
**Fix:** Use `minWidth: 44, minHeight: 44`, or 48 for Android. Add `hitSlop`.

### mobile/DriverStops.tsx:11 — P2
**Problem:** `Pressable` has `accessibilityRole="button"` but no `accessibilityLabel`. This is fine as long as the child text is "Refresh stops", but there is no pressed or disabled feedback. The search `TextInput` has no value, `onChangeText` or placeholder, so it does nothing. `fontSize: 15` is fixed and may not scale with the user's text-size setting if `allowFontScaling` is turned off.
**Fix:** Wire up the search input (`value`, `onChangeText`). Add pressed styling (`style={({pressed}) => …}`). Make sure fonts scale with the system setting.

### src/ParcelBoard.tsx:23-26 — P2
**Problem:** The Delete and Archive buttons repeat the same accessible name on every row. Screen-reader users can't tell which parcel an action applies to. Status ("Delayed"/"Ready") is plain text with no semantic grouping.
**Fix:** Add `aria-label={`Archive parcel for ${parcel.recipient}`}` and the same for Delete.

## P3

### src/ParcelBoard.tsx:15 — P3
**Problem:** The copy "Share a parcel view with your dispatch team." describes a share feature, but the UI has no share control. It misleads users.
**Fix:** Remove the line, or add the share control.

### src/ParcelBoard.tsx:14,17-19 — P3
**Problem:** The view filter is a `<nav>` with `aria-pressed` toggle buttons. `nav` is for navigation landmarks, and these buttons are a filter control. The `view` state is a loose `string`. There is no empty state when `visible` is empty.
**Fix:** Use `role="group"` with `aria-label="Parcel views"`, or a tablist or radio group. Type `view` as `"all" | "delayed"`. Show "No parcels" when the list is empty.

### src/ParcelBoard.tsx:28-29 — P3
**Problem:** The "Sync parcels" button is disabled with `aria-describedby`. Disabled buttons are not focusable, so keyboard and screen-reader users may never reach the explanation. It also has no `onClick`, so there is no sync handler.
**Fix:** Use `aria-disabled` with a guard in the handler so the button stays focusable. Add the `onClick`, and show progress with a live region.

### src/parcel.css:7-9 — P3
**Problem:** `.board button:focus { outline: none }` removes the focus ring for every focus source. `:focus-visible` restores it, so keyboard users are fine. Browsers that lack `:focus-visible` get no indicator. The rule applies to `.board` buttons only, so the inputs in `LookupForm` aren't covered. The `#1d5fd1` outline is fine on white. The dialog is not styled and is not positioned as an overlay, so it renders inline.
**Fix:** Drop the `:focus { outline: none }` rule and keep only `:focus-visible`. Style the dialog as an overlay with a backdrop.

### src/ParcelBoard.tsx:6 — P3
**Problem:** The props change from `open` to `remove`, `archive` and `syncing`, and `LookupForm` gains a required `loading` prop. These are breaking changes for any existing callers. The diff has no caller updates.
**Fix:** Confirm all call sites are updated. Make `loading` and `syncing` optional with a default of `false`.
