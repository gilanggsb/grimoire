import tempfile
import unittest
from pathlib import Path

from pipeline import counter, run


class PipelineTest(unittest.TestCase):
    def test_run_filters_level(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "app.log"
            path.write_text("INFO start\n# note\nERROR disk full\nERROR retry\n")
            self.assertEqual([r["message"] for r in run(path)], ["disk full", "retry"])

    def test_counter_send(self):
        gen = counter()
        self.assertEqual(next(gen), 0)
        self.assertEqual(gen.send(5), 5)
        self.assertEqual(next(gen), 6)


if __name__ == "__main__":
    unittest.main()
