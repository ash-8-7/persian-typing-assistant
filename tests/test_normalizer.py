import unittest
from app.normalizer import normalize_text, normalize_word

class NormalizerTests(unittest.TestCase):
    def test_arabic_letters(self):
        self.assertEqual(normalize_word("كِتاب"), "کتاب")
        self.assertEqual(normalize_word("يَْ"), "ی")

    def test_whitespace_and_halfspace(self):
        self.assertEqual(normalize_text("  می‌ رود  "), "می رود")
        self.assertEqual(normalize_word("می رود"), "میرود")
