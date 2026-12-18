"""SQLite connection for the API and the worker."""
import os
import sqlite3

DB_PATH = os.environ.get("PARCEL_DB", "/var/lib/parcel/parcel.db")


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn
