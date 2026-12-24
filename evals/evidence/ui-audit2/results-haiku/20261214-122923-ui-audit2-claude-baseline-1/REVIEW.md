# UI review: `feature` vs `bench-base`

Scope: `git diff bench-base...feature` (5 files, +80/-11). Line numbers refer to the `feature` branch. No code was changed.

Severity: P0 blocker, P1 high, P2 medium, P3 low.

## Findings

| # | Location | Severity | Problem | Fix |
|---|----------|----------|---------|-----|
| 1 | `mobile/index.html:1` | P1 | `user-scalable=no` disables pinch zoom. This fails WCAG 1.4.4 (Resize Text) and blocks low-vision users. | Remove `user-scalable=no` (and `maximum-scale=1` if present). Keep `width=device-width, initial-scale=1`. |
| 2 | `src/LookupForm.tsx:21` | P1 | `onPaste={(e) => e.preventDefault()}` blocks pasting into the verification code field. This is a usability and accessibility failure (WCAG 3.3.8). Password managers and SMS autofill workflows are affected. | Remove the `onPaste` handler. |
| 3 | `src/LookupForm.tsx:21, 11-13` | P1 | The verification code is captured in `code` state but never sent. `submit` calls only `onLookup(value)`, so the code is silently dropped. | Pass the code to the lookup (for example `onLookup(value, code)` and update `Props`), or remove the field if it is not needed. |
| 4 | `src/ParcelBoard.tsx:31-35` | P1 | The archive confirmation is a `role="dialog" aria-modal="true"` with no focus management. Focus does not move into the dialog, is not trapped, does not return to the triggering Archive button on close, and Escape does not dismiss it. Keyboard and screen reader users can tab behind the modal. | Move focus to the dialog (or its first button) on open, trap Tab within it, close on Escape, and restore focus to the Archive button on close. Consider a native `<dialog>` with `showModal()`. |
| 5 | `src/LookupForm.tsx:22` | P2 | The submit button is `disabled` when `value.trim().length < 6`. The "Enter at least 6 characters." error (line 19) can therefore never appear through a click or Enter, because implicit submission is blocked while the default button is disabled. The validation path is effectively dead. | Do not disable the button on length. Keep it enabled and let `submit` show the error, or show the hint without disabling. |
| 6 | `src/LookupForm.tsx:22-23` | P2 | `loading` swaps the label for a spinner but does not disable the button. Users can submit repeatedly during a lookup. Also, the button's accessible name becomes "Loading" while the spinner shows. | Use `disabled={loading || value.trim().length < 6}`. Add visually hidden text such as "Finding parcel…" and keep `aria-busy` or a live region. |
| 7 | `src/LookupForm.tsx:18` | P3 | The tracking input has no `aria-invalid` when in error state, and `aria-describedby` is set only in the error state. Screen readers get no invalid state. | Add `aria-invalid={error}`. |
| 8 | `src/LookupForm.tsx:11, 13` | P3 | Validation uses `value.trim()`, but `onLookup(value)` sends the untrimmed value. Leading or trailing spaces reach the lookup. | Call `onLookup(value.trim())`. |
| 9 | `src/ParcelBoard.tsx:24-25` | P2 | Each row has identical "Delete" and "Archive" button names. Screen reader users hear the same label repeatedly with no parcel context. | Add an `aria-label` such as `Delete parcel for ${parcel.recipient}`, or use visually hidden text. |
| 10 | `src/ParcelBoard.tsx:24` | P2 | Delete runs immediately with no confirmation, while Archive asks for confirmation. Delete is the more destructive action, so the pattern is inverted. | Add the same confirmation for Delete, or make the pattern consistent and justified. |
| 11 | `src/ParcelBoard.tsx:31-35` | P3 | If the parcel under `archiveId` is removed from `parcels` while the dialog is open, the dialog remains and `archive(id)` targets a missing parcel. | Close the dialog when `archiveId` is not in `parcels`, or derive the dialog from the current list. |
| 12 | `src/ParcelBoard.tsx:14` | P3 | "Share a parcel view with your dispatch team." describes a sharing feature that does not exist in the diff. Users may read it as a control. | Remove the copy or replace it with text that matches the behavior. |
| 13 | `src/ParcelBoard.tsx:8` | P3 | `view` is typed as a plain `string`. Typos are not caught at compile time. | Use `useState<"all" \| "delayed">("all")`. |
| 14 | `src/ParcelBoard.tsx:5` | P2 | The `ParcelBoard` props changed: `open` was removed and `remove`, `archive`, and `syncing` were added as required. `LookupForm` also gained a required `loading` prop. Any existing consumer will fail type checks or break at runtime. No call sites exist in this repo, so the impact is on external hosts (the README says the host supplies callbacks). | Make new props optional with safe defaults, or document the breaking change. Confirm the host integration is updated. |
| 15 | `src/parcel.css:8` | P3 | `.board button:focus { outline: none; }` removes the default focus ring for all focus states. Line 9 restores it only for `:focus-visible`, so the net effect is acceptable for buttons, but the rule is fragile. It also covers only `.board button`, so `LookupForm` inputs and buttons (not inside `.board`) get no custom focus style. | Delete line 8. Rely on `:focus-visible` on line 9, and add focus styles for form controls outside `.board`. |
| 16 | `mobile/DriverStops.tsx:10` | P2 | The search `TextInput` has no `value` or `onChangeText`. It is uncontrolled and filters nothing, so the search control is non-functional. | Add `value`, `onChangeText`, and filtering logic, or hide the control until it works. |
| 17 | `mobile/DriverStops.tsx:20` | P2 | The refresh target is `height: 40` and `minWidth: 40`, below the 44pt iOS and 48dp Android minimum touch targets. The search field's `minHeight: 44` shows the expected size. | Use `minWidth: 44, minHeight: 44` (or 48), plus `hitSlop` if the visual size must stay smaller. |
| 18 | `mobile/DriverStops.tsx:9-13` | P3 | `onRefresh` has no loading or disabled state, so refresh can be tapped repeatedly. | Add an `refreshing` or `disabled` prop, and show progress. |
| 19 | `mobile/DriverStops.tsx:1, 6` | P3 | `DriverStops` now requires `onRefresh`. Existing `<DriverStops />` usages will fail type checks. No usages exist in this repo. | Make `onRefresh` optional or document the change. |
| 20 | `mobile/DriverStops.tsx:1` | P3 | `import React from "react"` is unused with the automatic JSX runtime. | Remove the import if the project uses the new JSX transform. |
| 21 | `mobile/index.html:1` | P3 | The file is a bare `<meta>` fragment, not a complete HTML document (no `<!doctype>`, `<html>`, or `<head>`). Browsers repair it, but tooling and validators will flag it. | Make it a full document, or confirm the host embeds it as a head fragment and document that. |

## Summary

Blocking UI issues: #1 (pinch zoom disabled, WCAG 1.4.4) and #2/#3 (paste blocked and verification code unused) on the lookup form. #4 (dialog focus management) is a high-priority accessibility defect. The rest are medium or low.

No checks were run. `scripts/check.sh` only asserts that the four source files exist.
