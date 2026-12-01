# Clean

Project and user instructions override these rules. Run only when explicitly invoked.

1. Scan `.grimoire/plans/` and list every plan whose `status:` is `draft`, `replaced`, or `abandoned` (show path, status, and title).
2. If none match, report that no plans need cleaning and stop.
3. Ask the user to confirm which listed files to delete. Never delete without explicit confirmation.
4. Delete only the confirmed files. Leave `approved` and `done` plans untouched.
