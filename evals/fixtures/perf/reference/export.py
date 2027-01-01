"""CSV export of paid invoices for accounting."""


def export_invoices(db):
    orders = db.fetch_orders("paid")
    customers = db.fetch_customers(order["customer_id"] for order in orders)
    lines = ["invoice,customer,total"]
    for order in orders:
        lines.append(f"{order['id']},{customers[order['customer_id']]['name']},{order['total']:.2f}")
    return "\n".join(lines)
