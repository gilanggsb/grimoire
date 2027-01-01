# Investigate

Use when code is slow, janky, uses too much CPU, or memory grows, with no crash or hang. A hang, crash, or loop that never ends goes to `grimoire-debug` if installed.

## Steps

1. **State the symptom as a number.** What is slow or growing, where, and how much: "search takes 4 s for 10k rows", "heap grows 50 MB per screen open". Set the target from the budget order in `SKILL.md`. Without production access, ask the user for numbers or traces you cannot get.
2. **Reproduce and measure.** Build the smallest repeatable case with production-like data size. Run it 3 times or more and record the median as the baseline. Use a release or profile build for mobile and front-end.
3. **Profile before you guess.** Use a tool the project or platform already has:
   - Backend: the language profiler or flame graph, query logs, `EXPLAIN ANALYZE`, APM traces if the project has them.
   - Front-end: the browser Performance and Memory panels, a framework profiler, a bundle analyzer if installed.
   - Mobile: the platform profiler (Android Studio Profiler, Xcode Instruments, Flutter DevTools).
   - Memory growth: take heap snapshots before and after the same action repeated several times; objects that grow with each repeat are the leak.
4. **Form one hypothesis from the profile.** Write it as "X costs most because Y; changing Z should cut it to about N". Check the area files for the matching pattern.
5. **Fix one cause.** Change one thing, the biggest measured cost first. Keep behavior the same; run existing tests. A cache or batch must give the same results.
6. **Measure again.** Same case, same machine, same run count. If the number did not improve, undo the change and go back to step 4. Stop after 3 failed fixes and report what you measured and ruled out.
7. **Guard it.** Add a regression check where the project allows: a benchmark, a query-count assertion, a bundle size limit, or a test that the listener count returns to zero. Then search the repo for the same pattern and list each match; fix others only if the user asks.

## Report

- Symptom: the metric and where.
- Baseline: value, tool, input size, run count, and whether cold or warm.
- Cause: what the profile showed, with the file and line.
- Fix: what changed.
- Result: new value against the baseline and the budget (mark a default budget as `default`).
- Guard: the regression check added, or why none.
- Same pattern: other places found, or "none found" after a search.
- Not run: measurements you could not take, such as production traces or a real device.

If the work taught something durable, use `self-learn` in `grimoire` if installed. Write no other file.
