import unittest

from reportkit.stats import chunk, mean, percentile


class StatsTests(unittest.TestCase):
    def test_mean(self):
        self.assertEqual(mean([2, 4, 6]), 4)

    def test_mean_rejects_empty_values(self):
        with self.assertRaises(ValueError):
            mean([])

    def test_chunk_includes_short_final_group(self):
        self.assertEqual(list(chunk([1, 2, 3, 4, 5], 2)), [[1, 2], [3, 4], [5]])

    def test_percentile_interpolates(self):
        self.assertEqual(percentile([10, 20, 30, 40], 25), 17.5)

    def test_percentile_rejects_empty_values(self):
        with self.assertRaises(ValueError):
            percentile([], 50)


if __name__ == "__main__":
    unittest.main()
