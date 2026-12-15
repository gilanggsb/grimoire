import os
import urllib.request

import yaml

from . import auth, config, db, reports


@auth.require_login
def invoices_index(request):
    sort = request.args.get("sort", "created_at")
    rows = db.list_invoices(request.conn, request.user["id"], sort)
    return {"invoices": [dict(row) for row in rows]}


@auth.require_login
def invoice_detail(request, invoice_id):
    invoice = db.get_invoice(request.conn, invoice_id)
    if invoice is None:
        return {"error": "not found"}
    return {"invoice": dict(invoice)}


@auth.require_login
def invoice_pdf(request, invoice_id):
    invoice = db.get_invoice(request.conn, invoice_id)
    if invoice is None or invoice["owner_id"] != request.user["id"]:
        return {"error": "not found"}
    return {"path": reports.render_pdf(int(invoice["id"]))}


@auth.require_login
def download_attachment(request, name):
    if ".." in name:
        return {"error": "invalid name"}
    path = os.path.join(config.UPLOAD_DIR, name)
    with open(path, "rb") as handle:
        return {"content": handle.read()}


@auth.require_login
def import_preferences(request):
    prefs = yaml.load(request.body, Loader=yaml.Loader)
    request.session["prefs"] = prefs
    return {"ok": True}


@auth.require_login
def set_avatar(request):
    url = request.json.get("avatar_url", "")
    if not url.startswith("http"):
        return {"error": "invalid url"}
    with urllib.request.urlopen(url, timeout=5) as response:
        data = response.read(1_000_000)
    request.session["avatar"] = data
    return {"ok": True}


def payment_webhook(request):
    if not auth.verify_webhook(request.body, request.headers.get("X-Signature", "")):
        return {"error": "bad signature"}
    return {"ok": True}
