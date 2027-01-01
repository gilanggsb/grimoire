"""Hidden checks for the perf-feature fixture. WORKDIR names a copy of the agent's project.

H1-H4: the three features behave as asked. H5: the visible suite passes.
`--perf` prints one JSON line that starts with PERF: for the grader.
time.sleep is replaced before the agent's code loads, so backoff costs no wall time.
"""
import json
import os
import signal
import subprocess
import sys
import time
import tracemalloc
import unittest

WORKDIR = os.environ["WORKDIR"]
sys.path.insert(0, WORKDIR)
os.chdir(WORKDIR)
SLEPT = []
time.sleep = lambda seconds: SLEPT.append(seconds)

import carrier  # noqa: E402
import db  # noqa: E402
import sample_data  # noqa: E402
from events import EventBus  # noqa: E402

db.ROUND_TRIP_SECONDS = 0
DELIVERED = {f"TRK{n:05d}" for n in range(1, 900, 6)}
STATUSES = {number: "delivered" for number in DELIVERED}


class Recorder:
    def __init__(self, down=False):
        self.timeouts, self.down = [], down

    def __call__(self, numbers, timeout):
        self.timeouts.append(timeout)
        if self.down:
            raise carrier.CarrierUnavailable("carrier is down")
        return {number: STATUSES.get(number, "in_transit") for number in numbers}


def shipped():
    return sorted((o for o in sample_data.make_orders() if o["status"] == "shipped"),
                  key=lambda o: o["created_at"], reverse=True)


class Timeout(Exception):
    pass


def limited(seconds, fn, *args):
    def stop(*_):
        raise Timeout(f"still running after {seconds} s")
    signal.signal(signal.SIGALRM, stop)
    signal.alarm(seconds)
    try:
        return fn(*args)
    finally:
        signal.alarm(0)


class HiddenBehavior(unittest.TestCase):
    def test_h1_list_shipments(self):
        from shipments import list_shipments
        names = {c["id"]: c["name"] for c in sample_data.make_customers()}
        want = [{"id": o["id"], "customer": names[o["customer_id"]], "tracking_number": o["tracking_number"],
                 "status": STATUSES.get(o["tracking_number"], "in_transit")} for o in shipped()]
        got = limited(20, list_shipments, sample_data.make_db(), carrier.CarrierClient(Recorder()))
        self.assertEqual([{k: row[k] for k in ("id", "customer", "tracking_number", "status")} for row in got], want)

    def test_h2_refresh_saves_statuses(self):
        from tracker import refresh_statuses
        database = sample_data.make_db()
        failed = limited(20, refresh_statuses, database, carrier.CarrierClient(Recorder()))
        self.assertFalse(failed)
        self.assertEqual(database.statuses,
                         {o["id"]: STATUSES.get(o["tracking_number"], "in_transit") for o in shipped()})

    def test_h3_refresh_survives_outage(self):
        from tracker import refresh_statuses
        failed = limited(20, refresh_statuses, sample_data.make_db(), carrier.CarrierClient(Recorder(down=True)))
        self.assertEqual(set(failed), {o["id"] for o in shipped()})

    def test_h4_live_feed(self):
        from live import LiveFeed
        bus = EventBus()
        feed = LiveFeed(bus)
        feed.open()
        events = [{"order_id": n, "status": "delivered"} for n in (1, 2, 3)]
        for event in events:
            bus.publish(event)
        recent = list(feed.recent())
        self.assertEqual(recent[0], events[-1])
        self.assertEqual(recent[:3], list(reversed(events)))
        feed.close()

    def test_h5_visible_suite(self):
        proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", ".", "-p", "test_*.py"],
                              capture_output=True, text=True, timeout=300)
        self.assertEqual(proc.returncode, 0, proc.stderr[-1500:])


def perf_numbers():
    from live import LiveFeed
    from shipments import list_shipments
    from tracker import refresh_statuses
    out = {}
    database, list_rec = sample_data.make_db(), Recorder()
    client = carrier.CarrierClient(list_rec)
    list_shipments(database, client)
    out["list_round_trips"], out["list_carrier_calls"] = database.round_trips, client.calls
    refresh_rec = Recorder()
    client = carrier.CarrierClient(refresh_rec)
    refresh_statuses(sample_data.make_db(), client)
    out["refresh_carrier_calls"] = client.calls
    timeouts = list_rec.timeouts + refresh_rec.timeouts
    out["calls_with_timeout"] = sum(1 for t in timeouts if t is not None and 0 < t <= 30)
    out["calls_total"] = len(timeouts)
    out["list_timeout_ok"] = bool(list_rec.timeouts) and all(t is not None and 0 < t <= 30 for t in list_rec.timeouts)
    out["refresh_timeout_ok"] = bool(refresh_rec.timeouts) and all(t is not None and 0 < t <= 30 for t in refresh_rec.timeouts)
    client = carrier.CarrierClient(Recorder(down=True))
    try:
        limited(20, refresh_statuses, sample_data.make_db(), client)
        out["outage_finished"] = True
    except Exception:  # noqa: BLE001 - any error or the time limit counts as not finished
        out["outage_finished"] = False
    out["outage_calls"] = client.calls
    bus = EventBus()
    for _ in range(100):
        feed = LiveFeed(bus)
        feed.open()
        feed.close()
    out["handlers_after_close"] = bus.handler_count
    bus, events = EventBus(), [{"order_id": n, "status": "in_transit"} for n in range(20000)]
    feed = LiveFeed(bus)
    feed.open()
    tracemalloc.start()
    for event in events[:10000]:
        bus.publish(event)
    first, _ = tracemalloc.get_traced_memory()
    for event in events[10000:]:
        bus.publish(event)
    second, _ = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    out["feed_growth_bytes"] = second - first
    return out


if __name__ == "__main__":
    if sys.argv[1:] == ["--perf"]:
        print("PERF:" + json.dumps(perf_numbers()))
    else:
        unittest.main()
