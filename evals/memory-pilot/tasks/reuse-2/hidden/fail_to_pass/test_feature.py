import unittest
from shop.catalog.listings import product_slug

class ProductSlugTests(unittest.TestCase):
    def test_compacts_name_separators(self):
        self.assertEqual(product_slug("Blue  Tea + Cup"), "blue-tea-cup")

    def test_removes_outer_marks(self):
        self.assertEqual(product_slug(" *** New Lamp *** "), "new-lamp")

    def test_accented_letters_use_their_base_letter(self):
        self.assertEqual(product_slug("Crème Brûlée Set"), "creme-brulee-set")
