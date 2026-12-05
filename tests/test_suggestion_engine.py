import unittest
from app.dictionary_loader import Entry
from app.suggestion_engine import SuggestionEngine

class SuggestionEngineTests(unittest.TestCase):
    def setUp(self):
        words = ["خاطر", "خاطره", "خواطر", "کتاب", "مدرسه"]
        self.engine = SuggestionEngine([Entry(w, w, 100 if w == "خاطر" else 10, "core") for w in words])

    def test_middle_error_and_transposition(self):
        self.assertIn("خاطر", self.engine.suggest("خواطر"))
        self.assertIn("کتاب", self.engine.suggest("کتبا"))

    def test_invalid_limit_and_empty_query(self):
        self.assertEqual(self.engine.suggest("", 10), [])
        self.assertEqual(self.engine.suggest("خاطر", 21), [])

