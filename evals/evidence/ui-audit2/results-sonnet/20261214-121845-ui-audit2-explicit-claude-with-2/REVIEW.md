# UI review: bench-base...feature

No DESIGN.md or design system exists, so the generic rules applied. Line numbers refer to the `feature` branch.

Format: `path:line | severity | problem | fix`

mobile/index.html:1 | P1 | The viewport meta has `user-scalable=no`, which disables pinch zoom. Low-vision users cannot enlarge the page. | Use `width=device-width, initial-scale=1` and drop `user-scalable=no`. Do not set `maximum-scale=1` either.

src/LookupForm.tsx:21 | P1 | `onPaste` calls `preventDefault()` on the verification code field. Users cannot paste one-time codes from a password manager or SMS, and `autoComplete="one-time-code"` is defeated. | Remove the `onPaste` handler.

src/LookupForm.tsx:22 | P2 | Submit is `disabled` until the value has 6 or more characters. The field error at line 19 is never shown for short input, because a disabled button blocks submit by click and by Enter. The user gets no explanation of why they cannot continue. | Keep the button enabled. Validate on submit, and move focus to or announce the error.

src/LookupForm.tsx:23 | P2 | While loading, the button label is replaced by an empty `<span class="spinner">`. `.spinner` has no CSS anywhere in the repo, so the button renders blank. The label should stay visible while loading. | Keep "Find parcel" visible, and add a styled spinner beside it. Set `aria-busy` on the button, and prevent double submit with `aria-disabled` or a guard in `submit`.

src/LookupForm.tsx:18 | P3 | The tracking error is linked with `aria-describedby`, but the input has no `aria-invalid`. The error `<p>` is not announced when it appears. | Add `aria-invalid={error}` and `role="alert"` on the error, or move focus to the field. Also add `autoComplete="off"` or the right `inputMode` for tracking numbers.

src/ParcelBoard.tsx:24 | P2 | "Delete" runs `remove` immediately with no confirmation and no Undo. A mis-tap destroys a parcel, and it sits next to "Archive". | Confirm deletes, or show an Undo toast. Style the destructive action differently from Archive.

src/ParcelBoard.tsx:24 | P3 | Every row has identical "Delete" and "Archive" buttons. Screen reader users cannot tell which parcel a button acts on. | Add `aria-label={`Delete parcel for ${parcel.recipient}`}`, and the same for Archive.

src/ParcelBoard.tsx:31 | P2 | The `aria-modal` dialog has no focus management. Focus is not moved into it, there is no focus trap, Escape does not close it, and focus is not restored to the Archive button. Keyboard and screen reader users stay behind the "modal". There is also no backdrop or visual treatment, so it renders inline. | Move focus to Cancel on open, trap focus, close on Escape, and restore focus on close. Alternatively use native `<dialog>` with `showModal()`. Archive is reversible, so consider an inline confirm or Undo instead of a modal.

src/ParcelBoard.tsx:20 | P2 | The list has no empty state. The "Delayed" filter or an empty `parcels` array renders a blank area. | Render a message such as "No delayed parcels" with a next action, such as "Show all".

src/ParcelBoard.tsx:29 | P3 | While `syncing`, the button is `disabled` and so not focusable. The `aria-describedby` note ("Sync already in progress.") is therefore not reachable by keyboard. The status text change is not announced either. | Use `aria-disabled` so the button can still receive focus, and put `role="status"` on `#sync-note`. Show a visible progress state.

src/ParcelBoard.tsx:16 | P3 | The All/Delayed view is local state. It is lost on reload, and it cannot be shared or reached by back or forward. It is also wrapped in `<nav>` but uses buttons. | Keep the view in the URL, such as a `?view=delayed` query. Use links for navigation, or drop the `<nav>` wrapper and use a toggle group.

src/ParcelBoard.tsx:14 | P3 | The copy "Share a parcel view with your dispatch team." has no share control. It promises a feature the page lacks. | Remove the line, or add the share action.

mobile/DriverStops.tsx:20 | P2 | The Refresh target is 40 px high with a minimum width of 40 px, below the 44 px minimum touch target. | Use `minWidth: 44, minHeight: 44` (48 where space allows), or add `hitSlop`.

mobile/DriverStops.tsx:19 | P2 | The search input uses `fontSize: 15`. Text under 16 px in inputs is below the mobile minimum, and iOS zooms in on focus. | Use `fontSize: 16` or larger. Prefer a scalable text size.

UI review: 14 findings. Not run: render at 375 px and 1440 px, keyboard walkthrough, touch, screen reader, contrast measurement of rendered colors, reduced-motion check, safe-area check on device.
