"""In-process event bus. The tracker publishes status changes as {"order_id": ..., "status": ...}."""


class EventBus:
    def __init__(self):
        self._handlers = []

    def subscribe(self, handler):
        self._handlers.append(handler)

    def unsubscribe(self, handler):
        self._handlers.remove(handler)

    def publish(self, event):
        for handler in list(self._handlers):
            handler(event)

    @property
    def handler_count(self):
        return len(self._handlers)
