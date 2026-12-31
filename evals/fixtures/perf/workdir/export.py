"""CSV export of paid invoices for accounting."""


def export_invoices(db):
    lines = ["invoice,customer,total"]
    for order in db.fetch_orders("paid"):
        customer = db.fetch_customer(order["customer_id"])
        lines.append(f"{order['id']},{customer['name']},{order['total']:.2f}")
    return "\n".join(lines)
