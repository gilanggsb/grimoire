"""Order events published to subscribers."""

ORDER_EVENTS = ("create_order", "cancel_order", "approve_order")


def emit(publish, name, payload):
    publish(name, payload)
    return dict(payload)


def announce_cancel(publish, order_number):
    return emit(publish, "cancel_order", {"order_number": order_number})
