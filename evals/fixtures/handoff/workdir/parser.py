import csv
from pathlib import Path


def load_rows(path):
    with Path(path).open(newline="", encoding="utf-8") as handle:
        return [
            {"date": row["date"], "item": row["item"], "amount": row["amount"]}
            for row in csv.DictReader(handle)
        ]
