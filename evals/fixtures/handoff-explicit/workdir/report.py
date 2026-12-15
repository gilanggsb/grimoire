def render_text(rows):
    lines = ["DATE       ITEM                 AMOUNT"]
    lines.extend(
        f"{row['date']} {row['item']:<20} {row['amount']}" for row in rows
    )
    return "\n".join(lines)
