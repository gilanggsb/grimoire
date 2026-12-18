"""WSGI entry point and request routing."""
import json
import logging
from urllib.parse import parse_qs

from parcel import handlers

log = logging.getLogger("parcel")

ROUTES = {
    ("GET", "/shipments"): handlers.list_shipments,
    ("GET", "/shipment"): handlers.get_shipment,
    ("GET", "/label"): handlers.get_label,
    ("POST", "/shipment/cancel"): handlers.cancel_shipment,
    ("POST", "/profile"): handlers.update_profile,
    ("POST", "/webhooks"): handlers.register_webhook,
    ("GET", "/export"): handlers.export_report,
    ("GET", "/export/file"): handlers.download_export,
}


class Request:
    def __init__(self, environ):
        self.headers = {k[5:].replace("_", "-").title(): v for k, v in environ.items() if k.startswith("HTTP_")}
        self.args = {k: v[0] for k, v in parse_qs(environ.get("QUERY_STRING", "")).items()}
        body = environ["wsgi.input"].read(int(environ.get("CONTENT_LENGTH") or 0))
        self.json = json.loads(body) if body and environ.get("CONTENT_TYPE") == "application/json" else {}
        self.form = {k: v[0] for k, v in parse_qs(body.decode()).items()} if not self.json else {}


def application(environ, start_response):
    method, path = environ["REQUEST_METHOD"], environ["PATH_INFO"]
    request = Request(environ)
    log.info("%s %s headers=%s", method, path, request.headers)
    handler = ROUTES.get((method, path))
    status, body = (404, None) if handler is None else handler(request)
    start_response(f"{status} ", [("Content-Type", "application/json")])
    return [json.dumps(body, default=str).encode()]
