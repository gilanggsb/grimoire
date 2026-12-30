---
description: "Audit your own code, config, CI, and infrastructure files for security flaws; read-only"
agent: build
---

Load the `grimoire-security` skill. Audit the target below per its Steps and Checklist.

Target: $ARGUMENTS

If the target is empty, audit the diff when the user asks about changes, and the whole repo when not, as the skill's Steps say.
