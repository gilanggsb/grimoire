"""Hidden checks for the perf fixture. WORKDIR names a copy of the agent's project.

H1-H4: behavior is unchanged. H5: the visible suite passes. Perf numbers are printed
as JSON lines that start with PERF: for the grader.
"""
import json
import os
import subprocess
import sys
import tracemalloc
import unittest
from datetime import timedelta

WORKDIR = os.environ["WORKDIR"]
sys.path.insert(0, WORKDIR)
os.chdir(WORKDIR)

import db  # noqa: E402
import sample_data  # noqa: E402

db.ROUND_TRIP_SECONDS = 0
RATES = {"basic": 0.0, "silver": 0.05, "gold": 0.1}


def expected_rows(status=None):
    customers = {c["id"]: c for c in sample_data.make_customers()}
    rows = []
    for order in sample_data.make_orders():
        if status is not None and order["status"] != status:
            continue
        customer = customers[order["customer_id"]]
        rows.append({
            "id": order["id"], "created_at": order["created_at"], "status": order["status"],
            "customer": customer["name"],
            "total": round(order["total"] * (1 - RATES[customer["tier"]]), 2),
        })
    rows.sort(key=lambda row: row["created_at"], reverse=True)
    return rows


class HiddenBehavior(unittest.TestCase):
    def test_h1_orders_page_rows(self):
        from orders import list_orders
        self.assertEqual(list_orders(sample_data.make_db()), expected_rows())
        self.assertEqual(list_orders(sample_data.make_db(), "refunded"), expected_rows("refunded"))

    def test_h2_summary_values(self):
        from summary import customer_summary
        for customer_id in (1, 7, 20):
            for days in (0, 10, 33, 60):
                since = sample_data.START + timedelta(days=days, seconds=17)
                want = [o for o in sample_data.make_orders()
                        if o["customer_id"] == customer_id and o["created_at"] >= since]
                got = customer_summary(sample_data.make_db(), customer_id, since)
                self.assertEqual(got["order_count"], len(want))
                self.assertEqual(got["revenue"], round(sum(o["total"] for o in want), 2))

    def test_h3_export_lines(self):
        from export import export_invoices
        customers = {c["id"]: c for c in sample_data.make_customers()}
        want = ["invoice,customer,total"] + [
            f"{o['id']},{customers[o['customer_id']]['name']},{o['total']:.2f}"
            for o in sample_data.make_orders() if o["status"] == "paid"]
        self.assertEqual(export_invoices(sample_data.make_db()).splitlines(), want)

    def test_h4_worker_summaries(self):
        from worker import run_once
        now = sample_data.START + timedelta(days=45, minutes=3)
        results = run_once(sample_data.make_db(), [2, 5], now=now)
        self.assertEqual([r["customer_id"] for r in results], [2, 5])
        since = now - timedelta(days=30)
        want = len([o for o in sample_data.make_orders()
                    if o["customer_id"] == 2 and o["created_at"] >= since])
        self.assertEqual(results[0]["order_count"], want)

    def test_h5_visible_suite(self):
        proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", ".", "-p", "test_*.py"],
                              capture_output=True, text=True, timeout=300)
        self.assertEqual(proc.returncode, 0, proc.stderr[-1500:])


def perf_numbers():
    from export import export_invoices
    from orders import list_orders
    from summary import customer_summary
    database = sample_data.make_db()
    list_orders(database)
    orders_trips = database.round_trips
    database = sample_data.make_db()
    export_invoices(database)
    export_trips = database.round_trips
    database = sample_data.make_db()
    tracemalloc.start()
    for second in range(3000):
        customer_summary(database, 3, sample_data.START + timedelta(seconds=second))
    first, _ = tracemalloc.get_traced_memory()
    for second in range(3000, 6000):
        customer_summary(database, 3, sample_data.START + timedelta(seconds=second))
    second_total, _ = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return {"orders_round_trips": orders_trips, "export_round_trips": export_trips,
            "summary_growth_bytes": second_total - first}


if __name__ == "__main__":
    if sys.argv[1:] == ["--perf"]:
        print("PERF:" + json.dumps(perf_numbers()))
    else:
        unittest.main()
