import unittest

from shop.customers.directory import find_customer
from shop.customers.models import Customer


class CustomerDirectoryTests(unittest.TestCase):
    def test_email_lookup_is_forgiving(self):
        customer = Customer("Buyer@Example.com", "Buyer")
        self.assertIs(find_customer([customer], " buyer@example.COM "), customer)


if __name__ == "__main__":
    unittest.main()
