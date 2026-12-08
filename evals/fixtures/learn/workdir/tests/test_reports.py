import unittest

from reports.sales import render_amount


class ReportTests(unittest.TestCase):
    def test_preserves_text(self):
        self.assertEqual(render_amount("12.50"), "12.50")


if __name__ == "__main__":
    unittest.main()
