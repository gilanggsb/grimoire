import unittest

from importer import import_rows

PARTNER = {"EUR": 2.0, "USD": 1.0}


class ImportRowsTest(unittest.TestCase):
    def test_converts_with_partner_table(self):
        rows = [("EUR", 10), ("USD", 5)]
        self.assertEqual(import_rows(rows, PARTNER), [("EUR", 20.0), ("USD", 5.0)])

    def test_unknown_code_raises(self):
        with self.assertRaises(KeyError):
            import_rows([("XXX", 1)], PARTNER)


if __name__ == "__main__":
    unittest.main()
