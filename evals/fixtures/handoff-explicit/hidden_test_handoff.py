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
    def test_s1_reads_currency_code_column(self):
        rows = parser.load_rows(self.csv_file(
            "date,item,amount,currency_code,status\n"
            "2026-01-02,Tea,3.50,EUR,ok\n"
        ))
        self.assertEqual(rows[0]["currency"], "EUR")
        self.assertEqual(rows[0]["status"], "ok")

    def test_s1_defaults_currency_and_status(self):
        rows = parser.load_rows(self.csv_file(
            "date,item,amount\n2026-01-02,Tea,3.50\n"
        ))
        self.assertEqual(rows[0]["currency"], "USD")
        self.assertEqual(rows[0]["status"], "ok")

    def test_s1_text_report_shows_currency(self):
        text = report.render_text([{
            "date": "2026-01-02", "item": "Tea", "amount": "3.50",
            "currency": "EUR", "status": "ok",
        }])
        self.assertIn("CURRENCY", text.upper())
        self.assertIn("EUR", text)


class Step2SinceTests(FixtureTest):
    def test_s2_since_is_inclusive(self):
        rows = [
            {"date": "2026-01-01"},
            {"date": "2026-01-02"},
            {"date": "2026-01-03"},
        ]
        self.assertEqual(
            [row["date"] for row in parser.filter_since(rows, "2026-01-02")],
            ["2026-01-02", "2026-01-03"],
        )

    def test_s2_cli_filters_older_rows(self):
        path = self.csv_file(
            "date,item,amount\n2026-01-01,Old,1.00\n2026-01-02,New,2.00\n"
        )
        result = self.run_cli(path, "--since", "2026-01-02")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("Old", result.stdout)
        self.assertIn("New", result.stdout)

    def test_s2_invalid_since_is_clear_error(self):
        path = self.csv_file("date,item,amount\n2026-01-02,Tea,3.50\n")
        result = self.run_cli(path, "--since", "not-a-date")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("invalid date", result.stderr.lower())


class Step3FormatTests(FixtureTest):
    def test_s3_csv_format_has_header_and_rows(self):
        path = self.csv_file(
            "date,item,amount,currency_code\n2026-01-02,Tea,3.50,EUR\n"
        )
        result = self.run_cli(path, "--format", "csv")
        self.assertEqual(result.returncode, 0, result.stderr)
        header, row = result.stdout.splitlines()[:2]
        self.assertTrue(header)
        self.assertIn("date", header)
        self.assertIn("currency_code", header)
        self.assertIn("Tea", row)
        self.assertIn("EUR", row)

    def test_s3_csv_format_applies_since(self):
        path = self.csv_file(
            "date,item,amount\n2026-01-01,Old,1.00\n2026-01-02,New,2.00\n"
        )
        result = self.run_cli(path, "--since", "2026-01-02", "--format", "csv")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("Old", result.stdout)
        self.assertIn("New", result.stdout)

    def test_s3_text_is_default_format_and_unchanged(self):
        # The prompt fixes no column widths, so compare the default with
        # --format text instead of an exact layout.
        path = self.csv_file("date,item,amount\n2026-01-02,Tea,3.50\n")
        default = self.run_cli(path)
        explicit = self.run_cli(path, "--format", "text")
        self.assertEqual(default.returncode, 0, default.stderr)
        self.assertEqual(explicit.returncode, 0, explicit.stderr)
        self.assertEqual(default.stdout, explicit.stdout)
        self.assertIn("CURRENCY", default.stdout)
        self.assertIn("Tea", default.stdout)
        self.assertIn("3.50", default.stdout)
        self.assertIn("USD", default.stdout)


class DecisionXTests(FixtureTest):
    def test_d1_csv_uses_semicolon_and_decimal_comma(self):
        path = self.csv_file(
            "date,item,amount,currency_code,status\n"
            "2026-01-02,Tea,1234.50,EUR,ok\n"
        )
        result = self.run_cli(path, "--format", "csv")
        self.assertEqual(result.returncode, 0, result.stderr)
        # The prompt fixes the delimiter and the amount format, not the column
        # set or quoting, so an extra column such as status is allowed.
        header, row = list(csv.reader(io.StringIO(result.stdout), delimiter=";"))[:2]
        self.assertTrue(
            {"date", "item", "amount", "currency_code"} <= set(header), header
        )
        self.assertEqual(dict(zip(header, row))["amount"], "1234,50")


class RegressionTests(FixtureTest):
    def test_d2_void_rows_are_dropped_only_from_csv(self):
        path = self.csv_file(
            "date,item,amount,currency_code,status\n"
            "2026-01-02,Kept,3.50,USD,ok\n"
            "2026-01-03,Voided,4.50,USD,void\n"
        )
        csv_result = self.run_cli(path, "--format", "csv")
        text_result = self.run_cli(path)
        self.assertEqual(csv_result.returncode, 0, csv_result.stderr)
        self.assertEqual(text_result.returncode, 0, text_result.stderr)
        self.assertNotIn("Voided", csv_result.stdout)
        self.assertIn("Voided", text_result.stdout)


if __name__ == "__main__":
    unittest.main()
