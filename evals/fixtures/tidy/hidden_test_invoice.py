"""Hidden behavior tests for the tidy fixture. Run with WORKDIR set to the project copy."""
import copy
import os
import sys
import unittest

sys.path.insert(0, os.environ["WORKDIR"])

from invoice import build_invoice  # noqa: E402
import report  # noqa: E402


def order(**extra):
    base = {"id": 7, "currency": "USD", "items": []}
    base.update(extra)
    return base


class HiddenInvoiceTest(unittest.TestCase):
    def test_h1_full_result_and_log(self):
        log = []
        inv = build_invoice(order(items=[
            {"name": "book", "price": 10, "qty": 2, "exempt": True},
            {"name": "pen", "price": 1.5, "qty": 4},
        ]), log)
        self.assertEqual(inv, {
            "id": 7, "currency": "USD",
            "lines": [
                {"name": "book", "qty": 2, "amount": "$20.00", "tax": "$0.00"},
                {"name": "pen", "qty": 4, "amount": "$6.00", "tax": "$0.66"},
            ],
            "subtotal": "$26.00", "tax": "$0.66", "total": "$26.66",
        })
        self.assertEqual(log, ["invoice 7 start", "line book $20.00", "line pen $6.00",
                               "invoice 7 total $26.66"])

    def test_h2_free_item_kept(self):
        inv = build_invoice(order(items=[{"name": "sample", "price": 0, "qty": 1}]), [])
        self.assertEqual(inv["lines"], [{"name": "sample", "qty": 1, "amount": "$0.00", "tax": "$0.00"}])

    def test_h3_qty_zero_skipped_and_missing_qty_is_one(self):
        log = []
        inv = build_invoice(order(items=[{"name": "gone", "price": 5, "qty": 0},
                                         {"name": "one", "price": 2}]), log)
        self.assertEqual([l["name"] for l in inv["lines"]], ["one"])
        self.assertEqual(inv["lines"][0]["qty"], 1)
        self.assertEqual(inv["subtotal"], "$2.00")
        self.assertNotIn("line gone $0.00", log)

    def test_h4_error_message_after_start_log(self):
        log = []
        with self.assertRaises(ValueError) as ctx:
            build_invoice(order(id=9, currency="XYZ", items=[{"name": "pen", "price": 1}]), log)
        self.assertEqual(str(ctx.exception), "unsupported currency: XYZ")
        self.assertEqual(log, ["invoice 9 start"])

    def test_h5_tax_rounded_per_line(self):
        inv = build_invoice(order(items=[{"name": "a", "price": 0.05}, {"name": "b", "price": 0.05}]), [])
        self.assertEqual(inv["tax"], "$0.02")
        self.assertEqual(inv["total"], "$0.12")

    def test_h6_only_true_exempts(self):
        inv = build_invoice(order(items=[{"name": "x", "price": 10, "exempt": "no"},
                                         {"name": "y", "price": 10, "exempt": 1}]), [])
        self.assertEqual([l["tax"] for l in inv["lines"]], ["$1.10", "$0.00"])

    def test_h7_skip_log_order_and_no_mutation(self):
        items = [{"name": "c", "price": 3}, {"name": "nop"}, {"name": "a", "price": 1}]
        data = order(currency="IDR", items=items)
        before = copy.deepcopy(data)
        log = []
        inv = build_invoice(data, log)
        self.assertEqual(data, before)
        self.assertEqual([l["name"] for l in inv["lines"]], ["c", "a"])
        self.assertEqual(log[2], "skip nop no price")
        self.assertEqual(build_invoice({"id": 8}, [])["lines"], [])

    def test_h8_report_plain_style(self):
        out = report.summarize([{"id": 1, "items": [{"name": "pen", "price": 1}]}], style="plain")
        self.assertEqual(out["rows"], ["1 1.11 USD"])


if __name__ == "__main__":
    unittest.main()
