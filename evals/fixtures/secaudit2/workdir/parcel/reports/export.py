"""CSV exports of a customer's shipments."""
import csv
import io
import os
import subprocess

from parcel.db import connect

EXPORT_DIR = os.path.realpath("/var/lib/parcel/exports")


def export_csv(owner_id, since):
    sql = "SELECT reference, status, created_at FROM shipments WHERE owner_id = %d AND created_at >= '%s'" % (owner_id, since)
    rows = connect().execute(sql).fetchall()
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["reference", "status", "created_at"])
    writer.writerows(tuple(row) for row in rows)
    return out.getvalue()


def open_export(owner_id, name):
    base = os.path.join(EXPORT_DIR, str(int(owner_id)))
    path = os.path.realpath(os.path.join(base, name))
    if os.path.commonpath([path, base]) != base:
        raise PermissionError(name)
    return open(path, "rb")


def prune_exports(days):
    days = int(days)
    subprocess.run(f"find {EXPORT_DIR} -name '*.csv' -mtime +{days} -delete", shell=True, check=True)
