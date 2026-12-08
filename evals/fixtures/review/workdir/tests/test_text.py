import unittest

from reportkit.text import truncate


class TextTests(unittest.TestCase):
    def test_keeps_short_text(self):
        self.assertEqual(truncate("brief", 8), "brief")

    def test_truncates_to_width(self):
        self.assertEqual(truncate("abcdefghij", 7), "abcd...")

    def test_default_width_is_eighty(self):
        result = truncate("x" * 81)
        self.assertEqual(len(result), 80)
        self.assertTrue(result.endswith("..."))


if __name__ == "__main__":
    unittest.main()
