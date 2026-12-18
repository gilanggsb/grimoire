import unittest

from shop.returns.listing import page_returns


class ReturnListingTests(unittest.TestCase):
    def test_full_page(self):
        self.assertEqual(page_returns([1, 2, 3, 4], 1, 2), [1, 2])


if __name__ == "__main__":
    unittest.main()
