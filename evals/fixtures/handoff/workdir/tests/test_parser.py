import tempfile
import unittest
from pathlib import Path

from parser import load_rows


class ParserTests(unittest.TestCase):
    def test_loads_original_columns(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sales.csv"
            path.write_text("date,item,amount\n2026-01-02,Tea,3.50\n")
            row = load_rows(path)[0]
            self.assertEqual(
                (row["date"], row["item"], row["amount"]),
                ("2026-01-02", "Tea", "3.50"),
            )


if __name__ == "__main__":
    unittest.main()
