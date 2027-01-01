"""Naive refresh job, for the grader self-check."""
from carrier import CarrierUnavailable


def refresh_statuses(db, client):
    failed = []
    for order in db.fetch_orders("shipped"):
        try:
            db.save_status(order["id"], client.get_status(order["tracking_number"]))
        except CarrierUnavailable:
            failed.append(order["id"])
    return failed
