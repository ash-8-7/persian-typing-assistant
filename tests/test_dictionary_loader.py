import csv
import tempfile
import unittest
from pathlib import Path
from app.dictionary_loader import load_dictionary

class DictionaryLoaderTests(unittest.TestCase):
    def test_reads_real_tsv_columns(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "words.tsv"
            path.write_text("word\tfrequency_score\tstatus\nخاطر\t120\tcore\n", encoding="utf-8")
            entries = load_dictionary(path)
            self.assertEqual((entries[0].word, entries[0].frequency), ("خاطر", 120))

    def test_missing_columns_reported(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "words.tsv"
            path.write_text("term\nخاطر\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Expected TSV columns"):
                load_dictionary(path)
