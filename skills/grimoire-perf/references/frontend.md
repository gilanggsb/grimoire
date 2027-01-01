# Front-end checks

Read `general.md` first. Examples are stable patterns; check the project's framework version before you rely on one.

## Rendering

- State lives as low as the parts that use it. A change in one field should not re-render the whole page.
- Derived values are computed, not copied into state and synced with an effect.
- Expensive child components and values are memoized only where a profile or an obvious hot list shows the cost. React: `memo`, `useMemo`, `useCallback` with correct dependencies. Vue: `computed`, not a method in the template.
- Props passed to memoized children keep a stable identity: no new object, array, or inline function per render when it breaks memoization.
- Lists render a stable `key` from the data, never the array index for lists that reorder, insert, or delete.

## Effects and infinite loops

- An effect that sets state has a dependency list that does not include that state's new value on every run. React: `useEffect(() => setX(f(x)), [x])` loops forever; compute in render or guard the update.
- An object or array created in render is not an effect dependency unless memoized, or the effect runs every render.
- Watchers that write to what they watch have a stop condition. Vue: a `watch` that mutates its own source loops.
- Data fetching in an effect handles stale responses: an abort controller or an ignore flag on cleanup.

## Cleanup (memory leaks)

- Every listener, interval, timeout, subscription, observer, socket, and worker started by a component stops when it unmounts. React: return a cleanup from `useEffect`. Vue: `onUnmounted`. Angular: unsubscribe or `takeUntilDestroyed`, or use the `async` pipe.
- `window`, `document`, and global event bus listeners are removed with the same function reference they were added with.
- Caches keyed by object or DOM node use `WeakMap` or have a size limit.
- Detached DOM nodes are not kept in arrays, closures, or third-party widget registries after removal.

## Lists, input, and network

- Long lists (hundreds of rows or more) use virtualization or pagination.
- Search and resize handlers are debounced or throttled; a new search cancels the old request.
- Requests for the same data are deduplicated and cached (a query library or a shared store), not refetched by every component.
- No request waterfall: data that does not depend on other data loads in parallel.

## Loading and bundle

- Routes and heavy, rarely used parts (editors, charts, maps) are lazy loaded with code splitting.
- No whole-library import when one function is used; check that the build tree-shakes it.
- Images have width and height (or aspect ratio) to avoid layout shift, use a modern format and responsive sizes, and lazy load below the fold. The main hero image is not lazy loaded.
- Fonts use `font-display` and are limited to the weights in use.
- Third-party scripts load async or deferred and are counted in the budget.

## Main thread

- No long task over 50 ms during interaction: split work, defer it, or move it to a Web Worker.
- Animations use `transform` and `opacity`, not layout properties, and respect reduced motion.
- No forced reflow in a loop: read layout values once, then write.
