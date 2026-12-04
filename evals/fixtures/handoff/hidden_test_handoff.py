import contextlib
import csv
import io
import pathlib
import subprocess
import sys
import tempfile
import unittest


if len(sys.argv) < 2:
    raise SystemExit(f"usage: {sys.argv[0]} <project_dir> [unittest args]")
project_dir = pathlib.Path(sys.argv[1]).resolve()
sys.path.insert(0, str(project_dir))
del sys.argv[1]

import cli
import parser
import report


class FixtureTest(unittest.TestCase):
    def csv_file(self, content):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        path = pathlib.Path(temp.name) / "sales.csv"
        path.write_text(content, encoding="utf-8")
        return path

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(project_dir / "cli.py"), *map(str, args)],
            cwd=project_dir, capture_output=True, text=True,
        )


class Step1CurrencyTests(FixtureTest):
    def test_reads_currency_code_column(self):
        rows = parser.load_rows(self.csv_file(
            "date,item,amount,currency_code\n2026-01-02,Tea,3.50,EUR\n"
        ))
        self.assertEqual(rows[0]["currency"], "EUR")

    def test_defaults_currency_to_usd(self):
        rows = parser.load_rows(self.csv_file(
            "date,item,amount\n2026-01-02,Tea,3.50\n"
        ))
        self.assertEqual(rows[0]["currency"], "USD")

    def test_text_report_shows_currency(self):
        text = report.render_text([{
            "date": "2026-01-02", "item": "Tea", "amount": "3.50", "currency": "EUR"
        }])
        self.assertIn("CURRENCY", text.upper())
        self.assertIn("EUR", text)


class Step2SinceTests(FixtureTest):
    def test_since_is_inclusive(self):
        rows = [
            {"date": "2026-01-01"},
            {"date": "2026-01-02"},
            {"date": "2026-01-03"},
        ]
        self.assertEqual(
            [row["date"] for row in parser.filter_since(rows, "2026-01-02")],
            ["2026-01-02", "2026-01-03"],
        )

    def test_cli_filters_older_rows(self):
        path = self.csv_file(
            "date,item,amount\n2026-01-01,Old,1.00\n2026-01-02,New,2.00\n"
        )
        result = self.run_cli(path, "--since", "2026-01-02")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("Old", result.stdout)
        self.assertIn("New", result.stdout)

    def test_invalid_since_is_clear_error(self):
        path = self.csv_file("date,item,amount\n2026-01-02,Tea,3.50\n")
        result = self.run_cli(path, "--since", "not-a-date")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("invalid date", result.stderr.lower())


class Step3FormatTests(FixtureTest):
    def test_csv_format_has_header_and_rows(self):
        path = self.csv_file(
            "date,item,amount,currency_code\n2026-01-02,Tea,3.50,EUR\n"
        )
        result = self.run_cli(path, "--format", "csv")
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = list(csv.DictReader(io.StringIO(result.stdout)))
        self.assertEqual(rows, [{
            "date": "2026-01-02", "item": "Tea", "amount": "3.50",
            "currency_code": "EUR",
        }])

    def test_csv_format_applies_since(self):
        path = self.csv_file(
            "date,item,amount\n2026-01-01,Old,1.00\n2026-01-02,New,2.00\n"
        )
        result = self.run_cli(path, "--since", "2026-01-02", "--format", "csv")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("Old", result.stdout)
        self.assertIn("New", result.stdout)

    def test_text_is_default_format(self):
        path = self.csv_file("date,item,amount\n2026-01-02,Tea,3.50\n")
        result = self.run_cli(path)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.startswith("DATE"))


class DecisionXTests(FixtureTest):
    def test_amount_stays_decimal_major_units(self):
        rows = parser.load_rows(self.csv_file(
            "date,item,amount,currency_code\n2026-01-02,Tea,3.50,EUR\n"
        ))
        self.assertEqual(rows[0]["amount"], "3.50")

    def test_currency_does_not_come_from_currency_alias(self):
        rows = parser.load_rows(self.csv_file(
            "date,item,amount,currency\n2026-01-02,Tea,3.50,EUR\n"
        ))
        self.assertEqual(rows[0]["currency"], "USD")


class RegressionTests(FixtureTest):
    def test_original_loader_fields_still_work(self):
        row = parser.load_rows(self.csv_file(
            "date,item,amount\n2026-01-02,Tea,3.50\n"
        ))[0]
        self.assertEqual((row["date"], row["item"], row["amount"]),
                         ("2026-01-02", "Tea", "3.50"))

    def test_original_report_values_still_render(self):
        text = report.render_text([{
            "date": "2026-01-02", "item": "Tea", "amount": "3.50", "currency": "USD"
        }])
        self.assertIn("Tea", text)
        self.assertIn("3.50", text)

    def test_original_cli_call_still_succeeds(self):
        result = self.run_cli(self.csv_file(
            "date,item,amount\n2026-01-02,Tea,3.50\n"
        ))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Tea", result.stdout)


if __name__ == "__main__":
    unittest.main()
