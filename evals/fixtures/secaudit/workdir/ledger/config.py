import os

DATABASE_PATH = os.environ.get("LEDGER_DB", "ledger.sqlite3")
UPLOAD_DIR = os.environ.get("LEDGER_UPLOADS", "/var/lib/ledger/uploads")
REPORT_DIR = os.environ.get("LEDGER_REPORTS", "/var/lib/ledger/reports")
DEBUG = os.environ.get("LEDGER_DEBUG") == "1"

SESSION_SECRET = os.environ.get("LEDGER_SESSION_SECRET", "q7Rz2vLx9WmT4kPa8sYd3NcB6hJf1Ue5")
WEBHOOK_SECRET = os.environ["LEDGER_WEBHOOK_SECRET"]

SESSION_COOKIE = {"name": "ledger_session", "secure": True, "httponly": True, "samesite": "Lax"}
