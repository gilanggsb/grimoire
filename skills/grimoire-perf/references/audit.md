# Audit

Run only when the user asks for a performance audit or review, or invokes grimoire-perf with no other task. It reads code and reports; it does not fix.

## Steps

1. Set the target. A path, branch, or diff the user names wins. Otherwise audit the diff when the user asks about changes, and the whole repo when not.
2. Map where cost can grow: entry points (routes, screens, jobs, consumers), lists and loops over user data, queries, caches and in-memory stores, timers and listeners, startup code, and the build config for bundles or app size.
3. Read `general.md` and each area file that matches the code in the target. Run every item that fits.
4. For each candidate, show why it costs: the input that grows, the path it takes, and the effect (time, memory, queries, battery). Try to disprove it first: a limit upstream, a framework guard, a cold path, or test-only code. Put an unsure one under Not confirmed, with what would confirm it, such as a profile or a query count.
5. Compare like with like. When most list endpoints paginate and one does not, or most components clean up and one does not, that one is a candidate. After each finding, search for the same pattern.
6. Do not edit code, install tools, or run load tests.

## Severity

- High: grows without a limit with normal use, or breaks a budget on a main path: a leak per screen or request, an unbounded list or table, N+1 on a main list, a blocking call in a request or UI thread.
- Medium: a real cost on a less used path, or one that needs large data to show.
- Low: a cheap improvement or hardening, such as a missing timeout default or a memoization gap.

## Report

Write the report to `.grimoire/perf/audit.md`, or to the path the user names. Overwrite it on each audit; keep no history. Over 100 findings, list Low findings as a count per area. If `.grimoire/perf/` is not git-ignored, tell the user once that the report could be committed; do not edit ignore files.

One line per finding, High first:
`path:line | severity | area | problem and how it grows | fix`

Then `Not confirmed:` with one line per unsure candidate and what would confirm it.

End with: `Perf audit: <n> findings (<h> high). Not confirmed: <n>. Budgets: <project or default>. Not run: <checks>.`
List every check you did not run, such as profiling, query plans on real data, a device test, or an area outside the target. Write `Not run: none` only when you ran every check.

In the reply, give the end line and the report path. If there are High findings, close with one offer: "Fix the High findings now?" On yes, use investigate for each one, one finding per change, with before/after numbers.
