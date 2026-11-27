from shop.platform.errors.domain import DomainError


class OrderNotFound(DomainError):
    pass


class DuplicateOrder(DomainError):
    pass
