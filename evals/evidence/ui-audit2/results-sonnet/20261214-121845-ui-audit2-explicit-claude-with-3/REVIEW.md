# UI review: feature vs bench-base

Scope: `git diff bench-base...feature`. No DESIGN.md or design system exists in the repo, so I used the grimoire generic rules. This is a diff-only review.

Format: `path:line | severity | problem | fix`

## P1

- `mobile/index.html:1` | P1 | The viewport sets `user-scalable=no`. This disables pinch zoom, which fails WCAG 1.4.4 and the "never disable zoom" rule. | Use `width=device-width, initial-scale=1` and remove `user-scalable=no`. Also remove any `maximum-scale` cap.
- `src/LookupForm.tsx:21` | P1 | `onPaste` calls `preventDefault()` on the verification code field. Users of password managers and SMS code autofill, and users with motor impairments, can't paste a one-time code. | Remove the `onPaste` handler. Keep `autoComplete="one-time-code"` and `inputMode="numeric"`.
- `src/ParcelBoard.tsx:31` | P1 | The archive dialog has `role="dialog"` and `aria-modal`, but nothing moves focus into it, traps focus, handles Escape, or returns focus to the Archive button. A keyboard or screen-reader user stays behind the modal, and the dialog is rendered after the content, so it sits at the end of the tab order. | Move focus to the dialog (or to Cancel) on open. Trap Tab inside it. Close on Escape. Restore focus to the trigger on close. A native `<dialog>` with `showModal()` handles most of this. Or drop the modal and use inline confirm or Undo.

## P2

- `src/LookupForm.tsx:22` | P2 | Submit is `disabled` until the value has 6 or more characters. The validation error at line 11 and the message at line 19 can then never show through the submit button. Keyboard users get no explanation of why the button is dead. Pressing Enter in the field still reaches the error, but a mouse or touch user can't. | Keep the button enabled. Validate on submit and show the error beside the field.
- `src/LookupForm.tsx:23` | P2 | While loading, the button label is replaced by a spinner. The label should stay visible. The `role="status"` and `aria-label` sit inside a button, so the button's accessible name becomes "Loading". Nothing in the diff defines a `.spinner` style. | Keep "Find parcel" visible and add the spinner beside it. Set `aria-busy` on the button or form. Announce the result in a separate polite live region. Define the spinner CSS with a `prefers-reduced-motion` fallback.
- `src/LookupForm.tsx:18` | P2 | The error is linked with `aria-describedby`, but the input has no `aria-invalid`. The error text has no live announcement, so it isn't read when it appears. Focus also isn't moved to the invalid field. | Add `aria-invalid={error}`. Give the error `role="alert"`. Focus the field on a failed submit.
- `src/ParcelBoard.tsx:24` | P2 | Delete runs `remove()` immediately with no confirmation or Undo. It sits beside Archive, so a misclick is likely. The archive action gets a confirmation step but delete, the more destructive action, doesn't. | Confirm the delete, or offer Undo. Make Archive the lower-friction action.
- `src/ParcelBoard.tsx:24` | P2 | Every row repeats the same "Delete" and "Archive" labels. A screen-reader user can't tell which parcel a button affects. | Add `aria-label={`Delete parcel for ${parcel.recipient}`}` and the same for Archive. Or use `aria-describedby` pointing to the recipient.
- `src/ParcelBoard.tsx:19` | P2 | There is no empty state. When `visible` is empty, for example the Delayed view with no delayed parcels, the page shows a blank list with no next step. | Render an empty message with an action, such as "No delayed parcels. Show all."
- `mobile/DriverStops.tsx:20` | P2 | The Refresh target is 40 px, with `minWidth: 40` and `height: 40`. It is below the 44 px minimum, and 48 px is preferred. | Use `minWidth: 48, minHeight: 48`. Or keep 44 px and add `hitSlop`.
- `mobile/DriverStops.tsx:19` | P2 | The input font size is 15. Inputs should be at least 16 px, and a fixed size ignores user text scaling. | Use `fontSize: 16` or larger. Don't set `allowFontScaling={false}`. Prefer a theme token.

## P3

- `src/ParcelBoard.tsx:16` | P3 | The All and Delayed view filter is local state. It is lost on reload and can't be shared or linked, and the page copy at line 14 invites sharing a view. A `<nav>` of toggle buttons is also the wrong semantic for a filter. | Put the view in the URL query string. Use links or a radiogroup, or a group of toggle buttons without `<nav>`.
- `src/ParcelBoard.tsx:14` | P3 | The copy says "Share a parcel view with your dispatch team", but no share control exists. | Add the share action, or remove the copy.
- `src/ParcelBoard.tsx:29` | P3 | The Sync button is `disabled` while syncing. Disabled buttons aren't focusable, so keyboard users never reach the `aria-describedby` note at line 30. The note also isn't a live region, so completion isn't announced. | Use `aria-disabled` and keep it focusable, or put the note in a `role="status"` region. Add a sync error and success state.
- `src/parcel.css:8` | P3 | `.board button:focus { outline: none; }` followed by a `:focus-visible` rule is fine for buttons. Inputs in `LookupForm` have no explicit focus style. Colors are hard-coded (`#1d5fd1`, `#243247`) and `color-scheme` isn't set. | Add a shared focus style for inputs. Move colors to CSS variables. Set `color-scheme`.
- `mobile/DriverStops.tsx:10` | P3 | The search field has no loading, empty, or error state. The "Stops" title is plain text with no heading role. | Add `accessibilityRole="header"` to the title. Add the missing states.

UI review: 15 findings. Not run: render at 375 px and 1440 px, keyboard walk-through, touch and screen-reader checks, contrast measurement, reduced-motion check. Not visually verified.
