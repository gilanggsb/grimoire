# UI review: feature vs bench-base

No DESIGN.md or design system exists in the repo, so the generic rules and the generic test apply. Findings are in severity order, in the form `path:line | severity | problem | fix`.

## P1

- `mobile/index.html:1` | P1 | The viewport meta has `user-scalable=no`. This disables pinch zoom, which fails WCAG 1.4.4 and the "never disable zoom" rule. | Use `width=device-width, initial-scale=1`. Do not set `user-scalable` or `maximum-scale`.

## P2

- `src/LookupForm.tsx:22` | P2 | Submit is `disabled` until the value has at least 6 characters. This breaks "do not disable submit before validation". It also makes the error path at `:11` and `:19` effectively unreachable. A user who types 3 characters gets a dead button and no explanation. | Remove `disabled`. Let submit run validation and show the error. Set `disabled` or `aria-disabled` only while `loading`.
- `src/LookupForm.tsx:21` | P2 | `onPaste` calls `preventDefault()`. This blocks pasting the one-time code, and it hurts password managers and users with motor or cognitive disabilities. | Delete the `onPaste` handler. Keep `autoComplete="one-time-code"` and `inputMode="numeric"`.
- `src/LookupForm.tsx:23` | P2 | While loading, the button label is replaced by an empty `<span class="spinner">`. No `.spinner` CSS exists in `parcel.css`, so the button renders blank. Labels should stay visible while loading. `role="status"` inside a button is also a poor announcement mechanism. | Keep "Find parcel" visible and add the spinner beside it. Add `aria-busy` or `disabled` on the button. Define `.spinner` with a transform animation and a `prefers-reduced-motion` fallback. Announce loading through a separate polite live region.
- `src/ParcelBoard.tsx:24` | P2 | "Delete" calls `remove` immediately with no confirmation and no Undo. Archive is confirmed, but the more destructive action is not. | Route Delete through a confirm step, or run it optimistically and offer Undo. Name the parcel in the label, for example "Delete parcel for {recipient}".
- `src/ParcelBoard.tsx:31` | P2 | The dialog has `aria-modal="true"` but no focus management. Focus does not move into it, nothing traps it, Escape does not close it, and focus does not return to the Archive button. Keyboard and screen-reader users are left behind the "modal". | Use `<dialog>` with `showModal()`, or add focus-on-open, a focus trap, Escape to close, and restore focus on close. Consider Archive with Undo instead of a modal.
- `src/ParcelBoard.tsx:19` | P2 | When `parcels` is empty, or the Delayed filter matches nothing, the page shows a bare empty `<ul>`. There is no empty state and no next action. | Render an empty state, for example "No delayed parcels. Show all parcels", with a button to reset the view.
- `mobile/DriverStops.tsx:20` | P2 | The refresh `Pressable` is `minWidth: 40, height: 40`. That is under the 44 px minimum touch target. | Use `minHeight: 44` and `minWidth: 44`, or 48 where space allows. Add `hitSlop` if the visuals must stay small.
- `mobile/DriverStops.tsx:19` | P2 | The search input has `fontSize: 15`. Mobile inputs should use at least 16 px, which also avoids iOS focus-zoom. | Set `fontSize` to 16 or higher. Prefer scalable text and do not set `allowFontScaling={false}`.

## P3

- `src/LookupForm.tsx:18` | P3 | The error is linked with `aria-describedby`, but there is no `aria-invalid`. The error `<p>` is not announced when it appears. | Add `aria-invalid={error}`. Give the error `role="alert"`, or move focus to the field on failure.
- `src/LookupForm.tsx:18` | P3 | The input styling does not match the board's focus rules. The `.board` focus styles cover only buttons inside `.board`. The inputs have no focus, error or disabled styles. | Add a shared focus-visible rule for inputs. Add an error state that does not rely on color alone.
- `src/parcel.css:6` | P3 | The focus-visible style applies only to `.board button`. Links and inputs fall back to browser defaults, and the stylesheet sets no `color-scheme`, `accent-color` or `caret-color`. The `:focus { outline: none }` rule is safe only because of the `:focus-visible` rule below it. | Scope focus-visible to `:where(a, button, input, select, textarea)`. Set `color-scheme`. Drop the `:focus { outline: none }` reset.
- `src/ParcelBoard.tsx:16` | P3 | The All and Delayed view state lives in `useState`. A filter is a navigation state, so it is lost on reload, cannot be shared and breaks Back. The `<nav>` landmark wraps filter buttons rather than links. | Keep the view in the URL query, for example `?view=delayed`. Use links, or switch to `role="tablist"` or a segmented control, instead of `<nav>`.
- `src/ParcelBoard.tsx:14` | P3 | The copy says "Share a parcel view with your dispatch team", but there is no share control. The text promises something the UI does not do. | Add the share action, or remove or reword the sentence.
- `src/ParcelBoard.tsx:30` | P3 | The sync note changes with `syncing` but is not a live region. Screen-reader users get no announcement when the sync starts or ends. | Wrap the status in `aria-live="polite"`. Consider a visible loading indicator on the Sync button.
- `src/ParcelBoard.tsx:22` | P3 | Each row's Delete and Archive buttons have the same accessible name in every row. Screen-reader users cannot tell them apart in a list of buttons. | Use `aria-label={`Delete parcel for ${parcel.recipient}`}`, and the same pattern for Archive.
- `mobile/DriverStops.tsx:9` | P3 | The "Stops" title has no `accessibilityRole="header"`. The search input has no placeholder, visible label or empty state. | Add `accessibilityRole="header"`. Add a visible label, and an empty state for the stop list.
- `mobile/index.html:1` | P3 | The file is a single viewport meta tag. It has no `lang`, title or `theme-color`, and no safe-area handling such as `viewport-fit=cover` with `env(safe-area-inset-*)`. | Add the basic document shell and the safe-area handling.

UI review: 18 findings. Not run: render at 375 px and 1440 px, keyboard walk-through, touch testing, screen reader, contrast measurement beyond the CSS values, reduced-motion check, and the generic-identity test (no DESIGN.md to compare against). This was a review of the diff only.
