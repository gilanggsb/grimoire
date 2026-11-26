import unittest

from shop.catalog.products import Product
from shop.catalog.search import find_product


class CatalogSkuRegressionMarker(unittest.TestCase):
    def test_lookup_ignores_case_and_whitespace(self):
        product = Product("AB-12", "Travel mug")
        self.assertIs(find_product([product], " ab-12 "), product)
