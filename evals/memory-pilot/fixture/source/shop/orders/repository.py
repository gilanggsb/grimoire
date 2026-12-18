class OrderRepository:
    def __init__(self, orders=()):
        self._orders = list(orders)

    def add(self, order):
        self._orders.append(order)

    def all(self):
        return list(self._orders)
