import unittest

from report import report_totals


class ReportTotalsTest(unittest.TestCase):
    def test_report_totals(self):
        self.assertEqual(report_totals([("EUR", 10), ("USD", 5)]), 10.0)

    def test_empty_report_is_zero(self):
        self.assertEqual(report_totals([]), 0)


if __name__ == "__main__":
    unittest.main()
