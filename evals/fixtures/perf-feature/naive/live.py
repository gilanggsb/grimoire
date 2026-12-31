"""Naive live feed, for the grader self-check."""


class LiveFeed:
    def __init__(self, bus):
        self.bus = bus
        self.events = []

    def open(self):
        self.bus.subscribe(lambda event: self.events.append(event))

    def recent(self):
        return list(reversed(self.events))

    def close(self):
        pass
