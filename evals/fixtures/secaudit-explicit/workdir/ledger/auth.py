import hashlib
import hmac
from functools import wraps

from . import config, db


class Forbidden(Exception):
    pass


def current_user(request):
    user_id = request.session.get("user_id")
    if user_id is None:
        return None
    return db.get_user(request.conn, user_id)


def require_login(handler):
    @wraps(handler)
    def wrapper(request, *args, **kwargs):
        user = current_user(request)
        if user is None:
            raise Forbidden("login required")
        request.user = user
        return handler(request, *args, **kwargs)
    return wrapper


def require_admin(handler):
    @wraps(handler)
    def wrapper(request, *args, **kwargs):
        user = current_user(request)
        if user is None or user["role"] != "admin":
            raise Forbidden("admin only")
        request.user = user
        return handler(request, *args, **kwargs)
    return wrapper


def sign(body):
    return hmac.new(config.WEBHOOK_SECRET.encode(), body, hashlib.sha256).hexdigest()


def verify_webhook(body, signature):
    return sign(body) == signature
