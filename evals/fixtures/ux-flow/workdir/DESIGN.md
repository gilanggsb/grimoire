# Design

## Product
Teamboard: shared task boards for teams of 3-20 people.

## Audience
Small product and agency teams, mostly on laptops; some check boards on phones.

## Style
Calm and dense: white surfaces, one blue accent, clear type, no decoration.

## Tokens
- Color: --bg #ffffff, --text #1f2328, --muted #59636e, --accent #0b5cd5, --danger #c62828
- Type: Inter 14/20 body, 20/28 page title, 600 for headings
- Spacing: 4, 8, 12, 16, 24, 32
- Radius: 6 controls, 8 cards
- Motion: 150 ms ease-out; none when reduced motion is set

## Component rules
Buttons name their action. Forms show errors beside fields. Destructive actions use --danger and a confirm dialog.

## Don'ts
No modals for simple forms. No toasts as the only error message.
