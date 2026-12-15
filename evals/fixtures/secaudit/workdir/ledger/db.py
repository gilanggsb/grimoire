import sqlite3

from . import config

COUNTABLE_COLUMNS = {"status", "currency", "owner_id"}


def connect():
    conn = sqlite3.connect(config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_user(conn, user_id):
    return conn.execute("SELECT id, email, role FROM users WHERE id = ?", (user_id,)).fetchone()


def get_invoice(conn, invoice_id):
    return conn.execute("SELECT * FROM invoices WHERE id = ?", (invoice_id,)).fetchone()


def list_invoices(conn, owner_id, sort="created_at"):
    query = "SELECT * FROM invoices WHERE owner_id = ? ORDER BY " + sort
    return conn.execute(query, (owner_id,)).fetchall()


def count_by(conn, column):
    if column not in COUNTABLE_COLUMNS:
        raise ValueError(f"cannot count by {column}")
    return conn.execute(f"SELECT {column}, COUNT(*) FROM invoices GROUP BY {column}").fetchall()


def list_users(conn):
    return conn.execute("SELECT id, email, role FROM users ORDER BY id").fetchall()


def delete_user(conn, user_id):
    conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
