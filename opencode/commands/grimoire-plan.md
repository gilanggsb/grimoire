---
description: "Plan a feature or change: size it, pick an approach, save a plan file for approval, or run a saved plan"
agent: build
---

Load the `grimoire-plan` skill. Handle the request below per its steps.

Request: $ARGUMENTS

If the request is `clean`, run only the clean steps. If no request is given and `.grimoire/plans/` holds an `approved` or `in-progress` plan, offer to resume it; otherwise ask what to plan.
