"""Seed the local database with fake orders: python scripts/seed.py --orders N"""
import argparse
import os
import random
from datetime import date, timedelta

from sqlalchemy import create_engine, text

STATUSES = ["pending", "paid", "shipped", "cancelled"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--orders", type=int, default=1000)
    args = parser.parse_args()
    engine = create_engine(os.environ["DATABASE_URL"])
    rng = random.Random(42)
    with engine.begin() as conn:
        for i in range(args.orders):
            conn.execute(text("INSERT INTO orders (number, customer_name, status, total, due_date) "
                              "VALUES (:n, :c, :s, :t, :d)"),
                         {"n": f"K-{i}", "c": f"Customer {i % 997}", "s": rng.choice(STATUSES),
                          "t": rng.randint(10_000, 2_000_000), "d": date(2026, 1, 1) + timedelta(days=i % 365)})


if __name__ == "__main__":
    main()
