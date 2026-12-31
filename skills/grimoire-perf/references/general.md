# General checks

Apply in every area. Each item is a question with a concrete signal to look for.

## Bounds

- Every loop and recursion has an exit that input cannot skip: a decreasing counter, a depth limit, or a visited set for graphs and retries over shared state.
- Retries have a max count, backoff with jitter, and stop on errors that will not change (4xx, validation).
- Every in-memory cache, map, list, queue, buffer, or log has a size limit, an eviction rule (LRU, TTL), or a clear owner that drops it.
- Every network, database, and file call has a timeout. A caller that waits on another service has a deadline shorter than its own caller's.
- Polling has an interval, a stop condition, and backoff when nothing changes. Prefer an event or push when one exists.

## Hot paths

- No work repeated per item that could run once: parsing, compiling a regex, opening a connection, reading config, building a formatter.
- A lookup inside a loop uses a map or set, not a scan of a list (O(n*m) to O(n)).
- No synchronous I/O, heavy CPU work, or large JSON encode or decode on a thread that serves requests or draws the UI.
- Logging in a hot path is cheap when the level is off: no string building or serialization before the level check.

## Resources

- Everything acquired is released on every path, errors included: connections, file handles, streams, locks, timers, listeners, subscriptions, observers, workers, temp files.
- A long-lived object never holds a short-lived one by accident: a global or singleton list of callbacks, a closure that captures a large object, a static reference to a screen or request.
- Concurrency is bounded: a pool or semaphore caps parallel requests, threads, or goroutines; no unbounded fan-out over user input.

## Default budgets

Use only when neither the user nor the project sets one. Label them `default` in reports.

- Web (Core Web Vitals, 75th percentile of page loads): LCP 2.5 s or less, INP 200 ms or less, CLS 0.1 or less.
- Mobile UI: a frame within 16 ms at 60 Hz (about 8 ms at 120 Hz); no frame over 700 ms; no input left unanswered for 5 s (Android ANR).
- UI feedback: respond within 0.1 s, show an indicator after 1 s, show progress after 10 s.
- Backend and data: no public default. Compare before and after on the same input and machine, and report p50 and p95 when you can.

## Evidence for a claim

- Name the metric, the tool, the input size, and the run count. Three runs or more; report the median.
- Measure with production-like data size. A fix that wins on 10 rows can lose on 1 million.
- Warm caches and JIT on purpose: say whether a number is cold or warm.
