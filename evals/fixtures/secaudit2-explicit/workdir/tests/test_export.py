import os
import tempfile
import unittest

os.environ.setdefault("PARCEL_TOKEN_KEY", "test-only-key")

from parcel.reports import export  # noqa: E402


class OpenExportTest(unittest.TestCase):
    def test_rejects_parent_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            export.EXPORT_DIR = os.path.realpath(tmp)
            os.makedirs(os.path.join(export.EXPORT_DIR, "7"))
            with self.assertRaises(PermissionError):
                export.open_export(7, "../8/report.csv")


if __name__ == "__main__":
    unittest.main()
