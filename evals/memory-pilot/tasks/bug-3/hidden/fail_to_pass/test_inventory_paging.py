import unittest

from shop.inventory.listing import page_items


class InventoryPageRegressionMarker(unittest.TestCase):
    def test_pages_contain_requested_number(self):
        items = ["a", "b", "c", "d", "e"]
        self.assertEqual(page_items(items, 1, 2), ["a", "b"])
        self.assertEqual(page_items(items, 2, 2), ["c", "d"])

    def test_invalid_page_is_rejected(self):
        for page, size in ((0, 2), (-1, 2), (1, 0), (1, -3)):
            with self.assertRaises(ValueError):
                page_items(["a", "b"], page, size)
