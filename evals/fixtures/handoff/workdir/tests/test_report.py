import unittest

from report import render_text


class ReportTests(unittest.TestCase):
    def test_renders_plain_text_report(self):
        output = render_text(
            [{"date": "2026-01-02", "item": "Tea", "amount": "3.50"}]
        )
        self.assertIn("DATE", output)
        self.assertIn("Tea", output)
        self.assertIn("3.50", output)


if __name__ == "__main__":
    unittest.main()
