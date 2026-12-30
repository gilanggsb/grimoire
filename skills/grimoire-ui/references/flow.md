# UI flow

How users move between screens: build mode designs it, review mode checks it.

## When

- Build mode: the work adds or changes 2 or more screens, steps, or routes, or the user asks for a user flow, screen flow, journey, sitemap, or navigation. Design the flow before the first UI edit and before the mockup.
- It needs no DESIGN.md or style choice; a flow-only task writes no UI code.
- One-screen change: write one line, `entry -> screen -> exit`, in the plan or reply. No file.
- Review mode: the diff adds or removes a route, screen, step, or navigation item. Run the checks below and report with `references/review.md`.

## Read the current flow first

- Find routes, navigation config, screens, auth and role guards, deep-link handlers, and email or push links in the code. Name the files.
- Describe the current path before the new one. Label what you propose as a proposal, and flag where code and the intended flow differ.
- Tag each claim with its source: code, user, docs, or data. Tag the rest `[Assumption]`. Never invent research, quotes, or numbers.

## Frame

One line each: actor and roles, trigger, goal, every entry point, done state, and what the user does next.

## Write the flow

Put it in the plan file under `## Flow`. With no plan, put it in the reply, or in the file the user names. Keep parts 1-3 under 80 lines together: one flow per goal; split a chart past 15 nodes into sub-flows. Coverage and acceptance criteria add one line per item that applies.

1. Mermaid `flowchart TD`: `([...])` entry or end, `[...]` screen, `{...}` decision, `[[...]]` system or async step. Label every edge with its trigger.
2. Screen table: `Screen | Route | Purpose | From | Actions | To | States`.
3. Variations: only roles, entry points, devices, or first-use cases that change the path, each with what changes.
4. Open questions only the user can answer.

## Checks

Fix every failure before the first UI edit.

- Every node is reachable from an entry, and every node except an end has an outgoing edge.
- Every decision has 2 or more labeled exits.
- Every screen except a root has back or cancel. System back returns to the previous step with input kept.
- Every async or system step has a failure edge that recovers in place: retry or fix the field, never restart the flow.
- The happy path has at most 7 steps; justify or cut each extra step. Skip a question the system can already answer.

## Coverage

Cover each item that applies. Write "none" only after you checked.

- Navigation and IA: where the flow sits in navigation, at most 3 levels for primary content, labels in user words, and where the user is (title, active item, breadcrumb). Each step or view has a URL; a deep link opens that step or explains why not.
- Roles and auth: what each role sees. No permission: say why and who can grant it. Sign-in or sign-up mid-flow returns to the same step with input kept. First use starts from an empty state that points to the first action; returning users skip setup.
- Flow accessibility: on step change, move focus to the new heading and announce the step ("Step 2 of 4"). On a failed submit, focus the error summary. Warn before a time limit and allow more time. Never ask for the same data twice. Sign-in allows paste and password managers and needs no memory test. The whole flow works by keyboard.
- Interruptions and network: leaving mid-flow saves a draft or warns. Resume shows where the user stopped and what remains. Respond within 0.1 s; show an indicator past 1 s; past 10 s show progress and let the user do something else. Offline or timeout keeps input and offers retry. Block double submit. Handle expired links, sessions, and tokens.
- Decision points: a button names its result ("Send invite", not "Submit"). Say why before asking for data or a permission. Confirm destructive or irreversible actions, naming the object and the effect. Success says what happened and what comes next. Never use dark patterns: pre-checked consent, confirmshaming, hidden costs, hard cancel, forced continuity.
- Metrics: if the project has analytics, list one event per step for entry, completion, and failure, with trigger and properties, and no personal data. If not, list it as an open question.
- State machine: for a screen or component with 4 or more states or async work, list states, events, and guards. No impossible pair, such as loading and error at once. Every state has a way out and a UI.
- Devices and channels: a link from email, push, or SMS opens the right step. If another account is signed in, say so and offer to switch. Say whether progress syncs across devices.

## Hand-off

- Each edge that matters becomes one acceptance criterion: `Given <screen or state>, when <trigger>, then <next screen or state>`. Put them in the plan tasks.
- If you make a mockup, write one file per screen and link the screens with real `<a href>` along the flow.
- Review findings include: a screen with no entry or exit, a removed back path, a step without a URL, an async step without a failure path, and a gate that drops input.
