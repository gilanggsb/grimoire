# Plan Clean

Run only when the user invokes `grimoire-plan clean`.

1. Scan `.grimoire/plans/` and list each plan with its path, status, and title.
2. If none exist, report that no plans need cleaning and stop.
3. Ask which files to delete. Never delete without explicit confirmation.
4. Delete only confirmed files, each with its `<plan-id>/` folder, and log each deletion in `.grimoire/progress.md`. Only excess `done` plans may be auto-pruned, no other status.
