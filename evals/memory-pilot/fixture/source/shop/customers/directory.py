from shop.core.text import identifier


def find_customer(customers, email):
    wanted = identifier(email)
    for customer in customers:
        if identifier(customer.email) == wanted:
            return customer
    return None
