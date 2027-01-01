# Mobile checks

Read `general.md` first. Examples are stable patterns; check the project's framework and SDK versions before you rely on one.

## Lifecycle and leaks

- Every controller, stream subscription, listener, timer, observer, and animation is disposed when its screen or widget goes away. Flutter: cancel `StreamSubscription`, call `dispose()` on `AnimationController`, `TextEditingController`, `ScrollController`, and `FocusNode` in `State.dispose`. React Native: remove listeners and clear timers in the effect cleanup.
- No long-lived object holds a screen: no static or singleton reference to an Activity, Fragment, view, `BuildContext`, or view controller. Android: use the application context for long-lived work. iOS: capture `self` weakly (`[weak self]`) in stored closures and delegates.
- Async work that finishes after the screen closed does not touch it. Flutter: check `mounted` before `setState` after an `await`. Android: tie coroutines to `viewModelScope` or `lifecycleScope`.
- Background services, location updates, and sensors stop when no longer needed.

## Rendering and the UI thread

- No disk, network, database, image decode, or heavy JSON parse on the UI thread. Move it to an isolate, background thread, or coroutine dispatcher.
- Rebuilds stay small. Flutter: use `const` widgets, split large `build` methods, and scope `setState` or state listeners to the part that changes. Compose: keep state reads in the smallest composable and use stable types. React Native: memoize list items.
- Long lists build items lazily. Flutter: `ListView.builder`. Android: `RecyclerView` or `LazyColumn`. iOS: cell reuse. React Native: `FlatList` with `keyExtractor` and item layout when sizes are fixed.
- No layout or measurement work repeated per frame; animations run on the native or compositor thread where the framework allows.

## Images and media

- Images are decoded at display size, not full resolution. Flutter: `cacheWidth` / `cacheHeight`. Android: Coil or Glide sizing. iOS: downsample before display.
- Image and media caches have a memory and disk limit.
- Video and audio players release on screen exit.

## Network, battery, and data

- No tight polling: use push, sync on app open, or a backoff interval. Background work goes through the platform scheduler (WorkManager, BGTaskScheduler).
- Requests have timeouts, retry with backoff, and work on slow or no network with a cached or offline state.
- Large downloads and uploads resume or report progress, and respect metered networks.
- Local database queries run off the UI thread and use indexes on filtered columns.

## Startup and size

- Startup work is lazy: no SDK init, large asset load, or network wait before the first frame unless the first screen needs it.
- App size stays in budget: unused assets and libraries removed, images compressed, code shrinking enabled for release builds.
- Measure on a release or profile build on a real, mid-range device. Debug builds and emulators mislead.
