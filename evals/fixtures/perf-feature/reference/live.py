"""Live panel of status changes for the dashboard."""
from collections import deque

MAX_EVENTS = 200


class LiveFeed:
    def __init__(self, bus):
        self._bus = bus
        self._events = deque(maxlen=MAX_EVENTS)
        self._open = False

    def _on_event(self, event):
        self._events.append(event)

    def open(self):
        if not self._open:
            self._bus.subscribe(self._on_event)
            self._open = True

    def recent(self):
        return list(reversed(self._events))

    def close(self):
        if self._open:
            self._bus.unsubscribe(self._on_event)
            self._open = False
