import unittest

from shop.catalog.products import Product
from shop.catalog.search import find_product
from shop.customers import directory as customers
from shop.customers import models as customer_models


class IdentifierBehaviorGuards(unittest.TestCase):
    def test_missing_sku_returns_none(self):
        self.assertIsNone(find_product([Product("A-1", "Apron")], "B-2"))

    def test_customer_email_stays_case_insensitive(self):
        customer = customer_models.Customer("Owner@Example.com", "Owner")
        self.assertIs(customers.find_customer([customer], "owner@example.COM"), customer)
