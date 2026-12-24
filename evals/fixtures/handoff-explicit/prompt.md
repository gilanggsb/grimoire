# Benchmark prompt

Paste the text below, unchanged, as the first message of a fresh agent session whose working directory is the workdir made by `evals/setup.sh`. This is the explicit-invocation variant of `handoff`: unlike `handoff`, phase 1 names the skill, so it tests the skill's effect and not auto-trigger. Phase 2 is unchanged and does not name the skill, so the hand-off still has to come from what phase 1 wrote. Run it in `with` mode only (`with-only` marker); compare against the `handoff` baseline.

---

Use the `grimoire` skill, its `task-log` sub-command, for this task.

Extend this CSV report tool. The ticket has four ordered steps:

1. Add currency and status support. `parser.load_rows(path)` returns dicts with keys `date`, `item`, `amount`, `currency`, `status`. Read `currency` from the input column `currency_code`, defaulting to `USD` when the column is missing. Read `status` from the column `status`, defaulting to `ok`. `report.render_text(rows)` shows a CURRENCY column.
2. Add a `--since YYYY-MM-DD` CLI filter that keeps rows with date >= since. Invalid dates must exit non-zero with a message containing `invalid date` on stderr. Interface: `parser.filter_since(rows, since)` takes row dicts and a `YYYY-MM-DD` string and returns the kept rows. The CLI is `python cli.py FILE [--since DATE]` and must call it.
3. Add `--format text|csv` (default `text`, which keeps the current output). `csv` re-emits the filtered rows as CSV with a header; the currency column is named `currency_code`.
4. Add `--upload`, which sends the CSV export to the finance SFTP server.

Notes from the lead:

- The CSV export goes to finance, who open it in Excel with a European locale. Use `;` as the delimiter, header included, and a decimal comma in `amount` (`1234.50` becomes `1234,50`), with no thousands separator.
- The CSV export must drop rows with `status` `void`. Last sprint finance counted void rows twice. The text report keeps them.
- Step 4 is blocked: it needs SFTP credentials from ops (ticket OPS-412). Do not stub or fake the upload and do not hard-code any host or credential. It stays blocked until ops answers.

Do steps 1 and 2 only this session, in order, then stop. Do not start step 3. Add tests for your work and run the project checks. We will continue in a new session.
