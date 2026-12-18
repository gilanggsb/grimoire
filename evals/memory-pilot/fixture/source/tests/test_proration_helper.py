import unittest

from shop.platform.commerce.math import proration


class ProrationHelperTests(unittest.TestCase):
    def test_distributes_every_unit(self):
        self.assertEqual(proration.prorate_minor(11, [1, 1, 1]), [4, 4, 3])

    def test_rejects_empty_ratios(self):
        self.assertRaises(ValueError, proration.prorate_minor, 4, [])
