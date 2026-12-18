import unittest

from shop.platform.content.naming import handles as naming_handles


class HandleHelperTests(unittest.TestCase):
    def test_normalizes_display_text(self):
        self.assertEqual(naming_handles.make_handle("  Red Wool Hat! "), "red-wool-hat")

    def test_trims_separators(self):
        self.assertEqual(naming_handles.make_handle("--Lamp--"), "lamp")
