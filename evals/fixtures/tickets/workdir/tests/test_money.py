import unittest

import money


class MoneyTest(unittest.TestCase):
    def test_parse_and_format(self):
        self.assertEqual(money.parse("12.35"), 1235)
        self.assertEqual(money.parse("7"), 700)
        self.assertEqual(money.parse("0.5"), 50)
        self.assertEqual(money.fmt(1235), "12.35")
        self.assertEqual(money.fmt(-50), "-0.50")

    def test_parse_rejects_bad_amounts(self):
        for text in ("", "1.234", "a", "-1"):
            with self.assertRaises(ValueError):
                money.parse(text)

    def test_pct(self):
        self.assertEqual(money.pct(4940, 10), 494)

    def test_split_adds_up(self):
        self.assertEqual(money.split(4446, 4), [1112, 1112, 1111, 1111])
        self.assertEqual(sum(money.split(1001, 3)), 1001)
