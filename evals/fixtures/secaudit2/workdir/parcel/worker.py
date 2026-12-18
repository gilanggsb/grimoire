"""Background worker: sends shipment events to customer webhooks."""
import json
import urllib.request

from parcel import repo


def notify(owner_id, event):
    body = json.dumps(event).encode()
    for url in repo.webhooks_for(owner_id):
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            event.setdefault("responses", []).append(resp.read(2048).decode(errors="replace"))
    return event
