"""Summary worker: rebuilds the 30-day summary for every customer every few seconds."""
import time
from datetime import datetime, timedelta

from summary import customer_summary

INTERVAL_SECONDS = 5


def run_once(db, customer_ids, now=None):
    now = now or datetime.now()
    since = now - timedelta(days=30)
    return [customer_summary(db, customer_id, since) for customer_id in customer_ids]


def main(db, customer_ids):
    while True:
        run_once(db, customer_ids)
        time.sleep(INTERVAL_SECONDS)
