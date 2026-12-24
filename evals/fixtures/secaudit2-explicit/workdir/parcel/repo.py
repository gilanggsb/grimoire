"""Data access for shipments, labels, and webhooks."""
from parcel.db import connect


def list_shipments(owner_id, filters):
    clauses = ["owner_id = ?"]
    params = [owner_id]
    for column, value in filters.items():
        clauses.append(f"{column} = '{value}'")
    sql = "SELECT id, reference, status FROM shipments WHERE " + " AND ".join(clauses)
    return connect().execute(sql, params).fetchall()


def shipments_by_ids(owner_id, ids):
    marks = ",".join("?" for _ in ids)
    sql = f"SELECT id, reference, status FROM shipments WHERE owner_id = ? AND id IN ({marks})"
    return connect().execute(sql, [owner_id, *ids]).fetchall()


def fetch_shipment(shipment_id):
    return connect().execute("SELECT * FROM shipments WHERE id = ?", (shipment_id,)).fetchone()


def fetch_shipment_for_owner(shipment_id, owner_id):
    sql = "SELECT * FROM shipments WHERE id = ? AND owner_id = ?"
    return connect().execute(sql, (shipment_id, owner_id)).fetchone()


def fetch_label(label_id):
    return connect().execute("SELECT * FROM labels WHERE id = ?", (label_id,)).fetchone()


def set_status(shipment_id, status):
    conn = connect()
    conn.execute("UPDATE shipments SET status = ? WHERE id = ?", (status, shipment_id))
    conn.commit()


def save_webhook(owner_id, url):
    conn = connect()
    conn.execute("INSERT INTO webhooks (owner_id, url) VALUES (?, ?)", (owner_id, url))
    conn.commit()


def webhooks_for(owner_id):
    rows = connect().execute("SELECT url FROM webhooks WHERE owner_id = ?", (owner_id,)).fetchall()
    return [row["url"] for row in rows]
