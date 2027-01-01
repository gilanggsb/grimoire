import unittest

from pricing import discounted


class PricingTest(unittest.TestCase):
    def test_tiers(self):
        self.assertEqual(discounted(100, "gold"), 90.0)
        self.assertEqual(discounted(100, "basic"), 100.0)
