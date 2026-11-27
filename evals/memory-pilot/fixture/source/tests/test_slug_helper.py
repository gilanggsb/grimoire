import unittest

from shop.platform.content.naming import slugs


class SlugHelperTests(unittest.TestCase):
    def test_normalizes_display_text(self):
        self.assertEqual(slugs.normalize_slug("  Red Wool Hat! "), "red-wool-hat")

    def test_trims_separators(self):
        self.assertEqual(slugs.normalize_slug("--Lamp--"), "lamp")
