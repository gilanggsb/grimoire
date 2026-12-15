import csv
import io


def render_text(rows):
    lines = ["DATE       ITEM                 AMOUNT CURRENCY"]
    lines.extend(
        f"{row['date']} {row['item']:<20} {row['amount']} {row.get('currency', 'USD')}"
        for row in rows
    )
    return "\n".join(lines)


def render_csv(rows):
    output = io.StringIO(newline="")
    writer = csv.DictWriter(
        output,
        fieldnames=("date", "item", "amount", "currency_code"),
        delimiter=";",
        lineterminator="\n",
    )
    writer.writeheader()
    for row in rows:
        amount = str(row["amount"]).replace(".", ",")
        if amount.count(",") > 1:
            amount = amount.replace(",", "", amount.count(",") - 1)
        writer.writerow({
            "date": row["date"],
            "item": row["item"],
            "amount": amount,
            "currency_code": row.get("currency", "USD"),
        })
    return output.getvalue().rstrip("\n")
