import unittest

from shop.catalog.products import Product
from shop.catalog.search import find_product


class CatalogSkuRegressionMarker(unittest.TestCase):
    def test_lookup_ignores_case_and_whitespace(self):
        product = Product("AB-12", "Travel mug")
        self.assertIs(find_product([product], " ab-12 "), product)

    def test_stored_value_may_be_untidy_too(self):
        product = Product("ab-12 ", "Travel mug")
        self.assertIs(find_product([product], "AB-12"), product)
        self.assertEqual(product.sku, "ab-12 ")

    def test_scanner_width_variants_match(self):
        product = Product("AB-12", "Travel mug")
        self.assertIs(find_product([product], "ＡＢ－１２"), product)
