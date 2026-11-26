import unittest

from shop.catalog.products import Product
from shop.catalog.search import find_product
from shop.customers.directory import find_customer
from shop.customers.models import Customer


class IdentifierBehaviorGuards(unittest.TestCase):
    def test_missing_sku_returns_none(self):
        self.assertIsNone(find_product([Product("A-1", "Apron")], "B-2"))

    def test_customer_email_stays_case_insensitive(self):
        customer = Customer("Owner@Example.com", "Owner")
        self.assertIs(find_customer([customer], "owner@example.COM"), customer)
