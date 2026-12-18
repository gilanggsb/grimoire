def find_order(repository, number):
    for order in repository.all():
        if order.number == number:
            return order
    return None
