def active_windows(windows, now):
    return [window for window in windows if window[0] <= now < window[1]]
