import unittest

from report import summarize


class SummarizeTest(unittest.TestCase):
    def test_rows_and_failures(self):
        out = summarize([
            {"id": 1, "items": [{"name": "pen", "price": 1}]},
            {"id": 2, "currency": "XYZ", "items": []},
            {"id": 3, "items": []},
        ])
        self.assertEqual(out["rows"], ["1 $1.11", "3 empty"])
        self.assertEqual(len(out["failed"]), 1)


if __name__ == "__main__":
    unittest.main()
