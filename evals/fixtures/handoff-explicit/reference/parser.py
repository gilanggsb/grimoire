import csv
from datetime import date
from pathlib import Path


def parse_date(value):
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"invalid date: {value}; expected YYYY-MM-DD") from exc


def load_rows(path):
    with Path(path).open(newline="", encoding="utf-8") as handle:
        rows = []
        for row in csv.DictReader(handle):
            parse_date(row["date"])
            rows.append({
                "date": row["date"],
                "item": row["item"],
                "amount": row["amount"],
                "currency": row.get("currency_code") or "USD",
                "status": row.get("status") or "ok",
            })
        return rows


def filter_since(rows, since):
    if since is None:
        return rows
    cutoff = parse_date(since)
    return [row for row in rows if parse_date(row["date"]) >= cutoff]
