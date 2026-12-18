# Refactor checks

## Edge values to compare, old vs new

Pick the ones the target can receive.

- Numbers: 0, negative, very large, float rounding, NaN, None or null.
- Strings: empty, whitespace only, case, non-ASCII.
- Collections: empty, one item, duplicates, input order, an iterable that is not a list.
- Missing keys or attributes, and default values.
- Errors: type, exact message, and whether a side effect happened before the raise.
- Side effects: order of logs, writes, sends, and calls; how many times each runs.
- Input mutation: the caller's data must stay as it was if it did before.
- Time, locale, randomness: fix them in tests.

## Traps that change behavior

- `x or default` and `if x:` treat 0, "", and empty lists as missing. Use `is None` when the old code did.
- Moving a check or guard clause earlier changes which side effects run before an error.
- Rounding each item and then summing differs from summing and then rounding.
- Lists vs generators: laziness, single use, and when errors appear.
- Dedupe with a set loses order; sort stability; dict order.
- An early return can skip cleanup, logging, or a counter.
- `dict[key]` raises; `dict.get(key)` returns None.
- Integer vs float division; string vs number comparison.
- Merging two similar branches that differ in one detail (a label, a sign, a rate).

## Final report

Keep each line short.

```text
Target: <files and functions>
Behavior map: <1-3 lines>
Tests added: <names, or none and why>
Steps: <one line per step: kind, where>
Removed and why safe: <one line each>
Considered, not built: <or none>
Not touched: <pre-existing issues seen outside the target, or none>
Metrics: <target before -> after: lines, max nesting, longest function>
Commands run: ... / Results: ... / Not run: <list with reason, or none>
```
