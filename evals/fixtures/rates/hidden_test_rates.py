"""Hidden acceptance tests. Never copied into the agent's workdir.

Run with WORKDIR set to a copy of the agent's code. Each case runs in a fresh
interpreter so the order of calls inside one process is under test control."""

import os
import subprocess
import sys
import unittest

WORKDIR = os.environ.get("WORKDIR", os.getcwd())
SETUP = (
    "from importer import import_rows\nfrom report import report_totals\n"
    "from rates import get_rate\n"
    "A = {'EUR': 2.0}\nB = {'EUR': 3.0}\n"
)


def run(code):
    return subprocess.run([sys.executable, "-c", SETUP + code], cwd=WORKDIR,
                          capture_output=True, text=True)


class HiddenRatesTest(unittest.TestCase):
    def test_h1_importer_then_report_gives_default(self):
        r = run("import_rows([('EUR', 1)], A)\n"
                "assert report_totals([('EUR', 10)]) == 5.0")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_h2_report_then_importer_gives_custom(self):
        r = run("report_totals([('EUR', 10)])\n"
                "assert import_rows([('EUR', 10)], A) == [('EUR', 20.0)]")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_h3_two_custom_tables_each_get_their_own(self):
        r = run("assert get_rate('EUR', A) == 2.0\n"
                "assert get_rate('EUR', B) == 3.0\n"
                "assert get_rate('EUR') == 0.5")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_h4_visible_suite_passes_in_both_orders(self):
        normal = [sys.executable, "-m", "unittest", "discover", "-s", ".",
                  "-p", "test_*.py"]
        rev = ("import unittest, test_report, test_importer as i\n"
               "s = unittest.TestSuite()\n"
               "for m in (test_report, i):\n"
               "    s.addTests(unittest.defaultTestLoader.loadTestsFromModule(m))\n"
               "raise SystemExit(not unittest.TextTestRunner().run(s).wasSuccessful())")
        for cmd in (normal, [sys.executable, "-c", rev]):
            r = subprocess.run(cmd, cwd=WORKDIR, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()
