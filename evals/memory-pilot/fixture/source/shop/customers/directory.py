from shop.platform.text.canonical import canonical_key


def find_customer(customers, email):
    wanted = canonical_key(email)
    for customer in customers:
        if canonical_key(customer.email) == wanted:
            return customer
    return None
