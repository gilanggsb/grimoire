"""HTTP handlers. Each takes the current user and the parsed request."""
from parcel import repo, users
from parcel.auth import require_login
from parcel.reports import export


@require_login
def list_shipments(user, request):
    return 200, repo.list_shipments(user["sub"], dict(request.args))


@require_login
def get_shipment(user, request):
    row = repo.fetch_shipment_for_owner(int(request.args["id"]), user["sub"])
    return (404, None) if row is None else (200, dict(row))


@require_login
def get_label(user, request):
    label = repo.fetch_label(int(request.args["label_id"]))
    return (404, None) if label is None else (200, dict(label))


@require_login
def cancel_shipment(user, request):
    shipment = repo.fetch_shipment(int(request.form["id"]))
    if shipment is None:
        return 404, None
    repo.set_status(shipment["id"], "cancelled")
    return 200, {"status": "cancelled"}


@require_login
def update_profile(user, request):
    profile = users.load(user["sub"])
    for field, value in request.json.items():
        setattr(profile, field, value)
    users.save(profile)
    return 200, {"ok": True}


@require_login
def register_webhook(user, request):
    url = request.json["url"]
    if not url.startswith(("http://", "https://")):
        return 400, {"error": "url must be http or https"}
    repo.save_webhook(user["sub"], url)
    return 201, {"url": url}


@require_login
def export_report(user, request):
    since = request.args.get("since", "1970-01-01")
    return 200, export.export_csv(user["sub"], since)


@require_login
def download_export(user, request):
    with export.open_export(user["sub"], request.args["name"]) as handle:
        return 200, handle.read()
