import unittest

from shop.catalog.listings import product_slug


class ProductSlugGuards(unittest.TestCase):
    def test_plain_lowercase_name_is_unchanged(self):
        self.assertEqual(product_slug("teapot"), "teapot")

    def test_outer_whitespace_is_removed(self):
        self.assertEqual(product_slug("  green cup  "), "green-cup")
