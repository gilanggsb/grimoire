# UI review: bench-base...feature

No DESIGN.md and no project design system were found, so the generic rules in `ui-design-rules.md` apply.

Findings are in severity order, one per line: `path:line | severity | problem | fix`.

- mobile/index.html:1 | P1 | `user-scalable=no` disables pinch zoom, so low-vision users cannot enlarge the page. | Remove `user-scalable=no` (and any `maximum-scale`) from the viewport meta tag.
- src/LookupForm.tsx:21 | P1 | `onPaste` calls `preventDefault()` on the verification code field, which blocks pasting one-time codes. | Remove the `onPaste` handler.
- src/LookupForm.tsx:22 | P1 | The submit button is disabled while the tracking number has fewer than 6 characters. Enter-key submit is also blocked, so the error at line 19 can never appear and the user gets no reason why the form does nothing. | Keep the button enabled, run validation on submit, and show the error beside the field. Remove the `disabled` attribute.
- src/ParcelBoard.tsx:31 | P1 | The archive dialog has `aria-modal="true"` but focus does not move into it, nothing traps focus, Escape does not close it, and focus is not returned to the Archive button. Keyboard and screen reader users may not know the dialog opened and can tab behind it. | On open, focus the Cancel button (or the dialog container). Trap Tab inside the dialog. Close on Escape. On close, return focus to the Archive button that opened it.
- src/LookupForm.tsx:23 | P2 | While loading, the "Find parcel" label is replaced by an empty `<span>` with `role="status"` and an `aria-label`, so the button loses its visible name. The `spinner` class is not defined in any loaded CSS. | Keep "Find parcel" visible and add the spinner beside it. Give the status text, not only an `aria-label`, and style `.spinner` in the CSS.
- src/LookupForm.tsx:19 | P2 | The error paragraph is not announced, and the input has no `aria-invalid`. | Add `aria-invalid={error}` to the tracking input and `role="alert"` (or a polite live region) to the error paragraph.
- src/ParcelBoard.tsx:24 | P2 | "Delete" removes a parcel immediately with no confirmation, while "Archive" asks first. The two destructive actions are inconsistent. | Confirm deletion with the same dialog pattern, or add Undo. Fix the dialog focus issue at line 31 first.
- src/ParcelBoard.tsx:24 | P2 | Every row has identical "Delete" and "Archive" button names, so screen reader users hear many indistinguishable buttons. | Add the recipient to each name, for example `aria-label={`Delete parcel for ${parcel.recipient}`}`.
- src/ParcelBoard.tsx:30 | P2 | The sync status text changes ("Sync already in progress.") but is not announced. | Add `role="status"` (or `aria-live="polite"`) to the `#sync-note` paragraph.
- mobile/DriverStops.tsx:10 | P2 | The search input uses `fontSize: 15`. Inputs should be at least 16 px, and text should scale. | Set `fontSize` to at least 16 and avoid a fixed size where possible.
- mobile/DriverStops.tsx:20 | P2 | The refresh target is 40 px high, below the 44 px minimum. It also has no pressed or disabled feedback. | Use `height: 44` and `minWidth: 44`, or add `hitSlop`. Add a pressed style.
- src/parcel.css:8 | P3 | `.board button:focus { outline: none; }` removes the focus indicator for every focus. Browsers without `:focus-visible` support would show no focus at all. | Delete the `:focus` rule and keep only the `:focus-visible` outline.
- src/ParcelBoard.tsx:10 | P3 | The All/Delayed view is held in local state, so a refresh or shared link loses it. | Store the view in the URL query string.
- src/ParcelBoard.tsx:29 | P3 | The sync button has no visible disabled or hover style, and its label does not change while syncing. | Add disabled and hover styles, and show progress in the button label (for example "Syncing…") while keeping the name visible.
- src/ParcelBoard.tsx:20 | P3 | When the Delayed filter matches nothing, the list is blank with no empty-state message or next action. | Show an empty message such as "No delayed parcels" with a link or button to show all parcels.
- src/ParcelBoard.tsx:14 | P3 | "Share a parcel view with your dispatch team." promises a sharing feature that does not exist. | Remove the sentence, or add the sharing control it describes.

UI review: 16 findings. Not run: visual render at 375 px and 1440 px; keyboard walk-through in a browser; screen reader check (VoiceOver, NVDA, TalkBack); touch target measurement on a device; rendered contrast measurement; zoom and text-scaling test; loading, empty, error, and disabled states in a live view; reduced-motion check (the diff adds no motion); dark mode and safe areas on device; `scripts/check.sh`; persona walks (first-time user and assistive technology user).
