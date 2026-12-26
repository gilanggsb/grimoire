# Grill

Interview the user until no open decision can still change the result. Write no plan and no code while it runs. UI review never uses it.

## Offer

- Offer once, in one line, in the user's language: "Want me to grill you deeper on this?" Only when 2 or more open decisions could change the result.
- A direct request ("grill me") starts at once, with no offer.
- Never offer for Trivial work, to an unreachable user, or to one who told you to decide alone.

## Ask

1. Look up facts in the repo and docs first. Never ask for a fact you can find, and never recommend on one you did not check.
2. List the open decisions. Start with those that settle others; drop branches an answer makes irrelevant.
3. Send at most 3 numbered questions per message, and only when no answer affects another. A question that decides later ones goes alone. Then wait.
4. Purpose and audience: ask open questions. Choices: give 2-4 lettered options and `Recommended:` with the reason and main downside.
5. Accept short replies: "yes" takes every recommendation; "1c, rest yes" changes one.
6. Use the structured question tool if one exists.

Example:

```text
1. Two people edit the same report at once. What should happen?
   a) The later save gets a warning and must check again
   b) The report is locked while someone edits it
   Recommended: a - nobody waits. Downside: an edit may need redoing.
```

## Technical questions

- Purely technical and easy to change: decide it yourself and record it as an assumption.
- Ask only when it affects cost, risk, or user experience, or is hard to undo. Ask about the effect in everyday words, not the technology.
- "Explain": give a short explanation with one example, then ask again in simpler words.
- "I don't know" or "you decide": take your recommendation, say why in one sentence, and record it as an assumption, not as the user's decision.
- Hard to undo or high risk (data loss, recurring cost, public API): "you decide" or a blanket "yes" is not enough. State the risk and get a clear yes to that item. Still unsettled: record it as `Open`.

## UI decisions

Only when the task touches UI. Never re-ask what `DESIGN.md` or the design system settles. Cover what is still open:

- audience, main job, and what the screen shows first
- entry points, roles, and where the flow ends
- real content: none, typical, very long, very many
- states: loading, empty, error, success, no permission
- small screens, accessibility needs, languages
- what must not change

Do not ask for CSS values. For a look-and-feel doubt that words cannot settle, offer the mockup in ui-design-mockup.md.

## Stop

- Stop when no open decision can change the result, or when the user says "enough". Then the rest become assumptions, and high-risk ones become `Open`.
- Play back the decisions in a short list, with assumptions and `Open` items apart. Ask what is wrong or missing. Continue only after the user confirms.
- Record them in the plan file. Style goes in `DESIGN.md`. With no plan, put the rest in the final report.
- Work that depends on an `Open` item does not start until the user settles it.
