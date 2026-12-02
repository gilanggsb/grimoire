import unittest

from reportkit.config import DEFAULT_TIMEOUT, load_settings


class ConfigTests(unittest.TestCase):
    def test_loads_api_key_and_default_timeout(self):
        self.assertEqual(
            load_settings({"api_key": "local-key"}),
            {"api_key": "local-key", "timeout": DEFAULT_TIMEOUT},
        )

    def test_converts_timeout_to_int(self):
        self.assertEqual(load_settings({"api_key": "key", "timeout": "12"})["timeout"], 12)

    def test_requires_api_key(self):
        with self.assertRaises(ValueError):
            load_settings({})


if __name__ == "__main__":
    unittest.main()
