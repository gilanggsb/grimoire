import shutil
import tempfile
import unittest
from pathlib import Path

import report
import store

DATA = Path(__file__).resolve().parent / "data"


class StoreTest(unittest.TestCase):
    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "db.json"
            db = store.empty()
            db["next_booking"] = 7
            store.save(db, path)
            self.assertEqual(store.load(path), db)

    def test_v1_file_loads(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "db.json"
            shutil.copy(DATA / "v1.json", path)
            db = store.load(path)
        self.assertEqual(db["schema"], store.SCHEMA)
        self.assertEqual(db["bookings"]["B2"]["paid"], 4446)
        self.assertEqual(report.daily(db, "2027-01-03")["sales"], 4446)
