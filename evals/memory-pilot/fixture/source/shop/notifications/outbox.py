import uuid


def message_id():
    """Idempotency key for one outgoing message."""
    return uuid.uuid4().hex
