import unittest

from shop.inventory.listing import page_items
from shop.returns import listing as returns


class PagingBehaviorGuards(unittest.TestCase):
    def test_partial_final_inventory_page(self):
        self.assertEqual(page_items([1, 2, 3], 2, 2), [3])

    def test_return_pages_remain_complete(self):
        self.assertEqual(returns.page_returns([1, 2, 3], 1, 2), [1, 2])
