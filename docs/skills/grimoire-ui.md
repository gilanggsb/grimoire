# grimoire-ui

`grimoire-ui` keeps your UI consistent. It sets the style in a `DESIGN.md` file, maps user flows, builds screens by shared rules, offers HTML mockups and UI/UX grill interviews, and reviews UI changes with a severity-ranked list of findings.

## When to use it

Use it when you build or style a screen, component, page, or mobile view, when you design a user flow or navigation, when you create or update `DESIGN.md`, or when you review a UI diff.

Skip it for code with no UI.

## Try it

- "Build a settings page for the app. Follow our design."
- "Review this diff for UI problems."
- "Design the user flow for team invites before we build it."

Call it by name: `/grimoire-ui` in Claude Code, OpenCode, and Antigravity, or `$grimoire-ui` in Codex (or describe the UI task in plain words).

## How it works

Two paths: build and review.

```mermaid
flowchart TD
    A[You ask for UI work] --> B{Build or review?}
    B -- Build --> C[Agent looks for DESIGN.md<br/>and existing tokens]
    C --> D{Style already set?}
    D -- Yes --> E[Agent follows it]
    D -- No --> F[Agent offers 3 styles<br/>and you choose]
    F --> G[Agent writes DESIGN.md]
    E --> H[Agent builds the UI<br/>and checks it at 2 widths]
    G --> H
    B -- Review --> I[Agent checks the diff<br/>against the rules]
    I --> J[Agent lists findings<br/>P0 to P3]
```

Left out of this chart: no design source and nobody to ask (the agent stops), the grill offer, the user flow step, and the mockup offer. See the detailed flow.

<details>
<summary>Detailed flow</summary>

```mermaid
flowchart TD
    A[UI work] --> B{Mode?}

    B -- Build --> C[Check DESIGN.md and tokens:<br/>Tailwind theme, CSS variables,<br/>tokens.json, mobile theme]
    C --> D{Design source exists?}
    D -- Yes --> E[Follow it, no debate.<br/>Tokens but no DESIGN.md:<br/>offer to summarize them]
    D -- No --> F{Can you ask the user?}
    F -- No --> G[Stop: NEEDS_CLARIFICATION,<br/>no search]
    F -- Yes --> H[Ask product and audience.<br/>Search trends up to 3 times<br/>if a search tool exists]
    H --> I[Offer 3 style options<br/>with fit and risk,<br/>mark one recommendation]
    I --> J[You choose]
    J --> K[Write DESIGN.md<br/>at the project root]
    E --> FL{2+ screens or steps?}
    K --> FL
    FL -- Yes --> FD[Map the user flow from the code:<br/>chart, screen table, checks]
    FD --> MK
    FL -- No --> MK{New screen or style,<br/>look still open?}
    MK -- Yes --> MO[Offer an HTML mockup once,<br/>up to 2 revisions]
    MO --> L[Build the UI with<br/>project components]
    MK -- No --> L
    L --> M{Can render the view?}
    M -- Yes --> N[Check 375 px and 1440 px]
    M -- No --> O[Say: not visually verified]

    B -- Review --> P[Read DESIGN.md,<br/>follow it]
    P --> Q[Trace the main task:<br/>keyboard, pointer, touch]
    Q --> R[Check labels, focus, contrast,<br/>states, layouts, motion]
    R --> PF[Long lists, images, re-renders:<br/>grimoire-perf check if installed]
    PF --> S{Project has own<br/>design system?}
    S -- No --> T[Apply the generic test]
    S -- Yes --> U
    T --> U[Report path:line, P0-P3,<br/>problem, fix]
    U --> V[End line lists<br/>checks not run]
```

</details>

## What you get

- Build: a `DESIGN.md` at the project root, about 4 KB at most, with product, audience, style, tokens, component rules, and don'ts. It is updated in place, with no history log.
- Review: one line per finding, `path:line | P0-P3 | problem | fix`, in severity order, with no scores. P0 means the main task cannot be done. P1 means a major barrier or a WCAG AA failure.
- When the review meets long lists, images, or re-renders, it applies the front-end or mobile checklist of [grimoire-perf](grimoire-perf.md) if installed.
- The review ends with `UI review: <count> findings. Not run: <checks>.` A review of code alone did not run render, keyboard, touch, or screen reader checks, and it says so.
- In build mode, when 2 or more UI decisions are open, the agent offers a short interview once (see grill mode in [grimoire-plan](grimoire-plan.md)).
- Each of the 3 style options names an example: linked when a search found it, marked "not checked" when it comes from memory.
- When the work spans 2 or more screens, steps, or routes, or you ask for a user flow or navigation, the agent first reads the current routes, guards, and links in the code, then writes the flow in the plan (or the reply, or the file you name): a Mermaid chart with every edge labeled, a screen table, and only the variations that change the path. Before any UI edit it checks that no screen is a dead end, every decision has labeled exits, every screen but the root has a way back, every async step recovers in place, and the happy path has at most 7 steps. It also covers navigation and URLs, roles and sign-in mid-flow, focus and step announcements, interruptions and slow networks, button words and confirmations, analytics without personal data, state machines, and links that open from email or push. Each important edge becomes an acceptance criterion. A one-screen change gets a one-line flow.
- For a new screen or style with a look-and-feel decision still open, the agent offers once a throwaway HTML mockup at `.grimoire/mockups/<screen>.html` before the real code. You open the file in a browser, or see captures at 375 px and 1440 px when the agent can render. It allows up to 2 revisions, then builds with the project's own components and deletes the mockup. It is skipped for small changes, when you said to decide alone, and when the project has Storybook or a preview route. Inside a `grimoire-plan` plan, the mockup is saved at `.grimoire/plans/<plan-id>/<screen>.html`, committed with the plan, and deleted with it.

## Limits

- The project design system and `DESIGN.md` always win over the generic rules.
- With no way to render, the agent says "not visually verified".
- The agent sends only generic terms in a trend search, never project names or details.
- Benchmark status: the review path is PROVEN on Claude Sonnet when you call it by name. On the `ui-audit2-explicit` test (a UI diff with 8 planted problems and 3 decoys), Sonnet passed 3 of 3 runs, +6.0 points over runs without the skill. Claude Haiku is borderline: +3.7 over 3 runs, below the bar of 4, and +5.6 over 5 runs, with every run passing. A prompt that does not name the skill is not proven, and the build path, including the mockup step, has no benchmark. The user flow step (0.22.0) passed a reviewed run when you call it by name: on Claude Opus 5.5, 3 of 3 runs scored 20/20 against a baseline mean of 15.0 (+5.0), through separate agents and reviewers rather than `make bench`. Most of the gap is the flow chart and the acceptance criteria. Haiku and auto-trigger are not tested. See [the benchmark results](../../evals/README.md).

## Full rules

- [`SKILL.md`](../../skills/grimoire-ui/SKILL.md): scope, guardrails, build mode, and routing.
- [`rules.md`](../../skills/grimoire-ui/references/rules.md): visual, accessibility, mobile, theme/i18n/RTL, keyboard/focus, and anti-generic rules.
- [`review.md`](../../skills/grimoire-ui/references/review.md): severity, check order, persona walk, generic test, file-line citation rule, and report.
- [`template.md`](../../skills/grimoire-ui/references/template.md): the `DESIGN.md` format.
- [`flow.md`](../../skills/grimoire-ui/references/flow.md): user flows, navigation, and flow checks.
- [`mockup.md`](../../skills/grimoire-ui/references/mockup.md): the optional HTML mockup in build mode.
- [`ui-grill.md`](../../skills/grimoire-ui/references/ui-grill.md): UI/UX-specific grill decisions (reuses `grimoire`'s `grill` mode mechanics when installed).
- [`code-rules.md`](../../skills/grimoire/references/code-rules.md): also applies to the code the UI work changes when `grimoire` is installed.
