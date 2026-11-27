import unittest

from shop.platform.commerce.math import allocation


class AllocationHelperTests(unittest.TestCase):
    def test_distributes_every_cent(self):
        self.assertEqual(allocation.allocate_cents(11, [1, 1, 1]), [4, 4, 3])

    def test_rejects_empty_weights(self):
        with self.assertRaises(ValueError):
            allocation.allocate_cents(4, [])
