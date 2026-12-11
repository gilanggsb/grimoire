import unittest

from catalog import Catalog


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.catalog = Catalog()
        self.catalog.add("bk-1", "The Long Way", copies=2)

    def test_add_and_get_book(self):
        self.assertEqual(self.catalog.get("bk-1")["title"], "The Long Way")
        self.assertEqual(self.catalog.get("bk-1")["available"], 2)

    def test_reserving_and_returning_a_copy(self):
        self.catalog.reserve_copy("bk-1")
        self.assertEqual(self.catalog.get("bk-1")["available"], 1)
        self.catalog.return_copy("bk-1")
        self.assertEqual(self.catalog.get("bk-1")["available"], 2)

    def test_cannot_reserve_past_inventory(self):
        self.catalog.reserve_copy("bk-1")
        self.catalog.reserve_copy("bk-1")
        with self.assertRaises(ValueError):
            self.catalog.reserve_copy("bk-1")


if __name__ == "__main__":
    unittest.main()
