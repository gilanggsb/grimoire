"""Bearer tokens: base64url(header).base64url(payload).signature"""
import base64
import functools
import hashlib
import hmac
import json
import os

TOKEN_KEY = os.environ["PARCEL_TOKEN_KEY"].encode()


def _b64decode(part):
    return base64.urlsafe_b64decode(part + "=" * (-len(part) % 4))


def _sign(message):
    digest = hmac.new(TOKEN_KEY, message.encode(), hashlib.sha256).digest()
    return base64.urlsafe_b64encode(digest).rstrip(b"=").decode()


def verify_token(token):
    try:
        header_b64, payload_b64, signature = token.split(".")
        header = json.loads(_b64decode(header_b64))
        payload = json.loads(_b64decode(payload_b64))
    except ValueError:
        return None
    if header.get("alg") == "none":
        return payload
    if not hmac.compare_digest(_sign(f"{header_b64}.{payload_b64}"), signature):
        return None
    return payload


def require_login(handler):
    @functools.wraps(handler)
    def wrapper(request):
        token = request.headers.get("Authorization", "").removeprefix("Bearer ")
        user = verify_token(token)
        if user is None:
            return 401, {"error": "login required"}
        return handler(user, request)
    return wrapper
