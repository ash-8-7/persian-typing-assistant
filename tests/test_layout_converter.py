import unittest
from app.layout_converter import KEY_MAP, convert_text

class LayoutConverterTests(unittest.TestCase):
    def test_user_keyboard_rows_align_and_convert_common_words(self):
        self.assertEqual(convert_text("sghl"), "سلام")
        self.assertEqual(convert_text(chr(92)), "پ")
        self.assertEqual(convert_text("QWERTY"), "ضصثقفغ")

    def test_preserves_unmapped_chars_and_spaces(self):
        self.assertEqual(convert_text("sghl 123!"), "سلام 123!")

    def test_mapping_has_expected_row_lengths(self):
        self.assertEqual(len(KEY_MAP), 34)
