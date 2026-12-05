"""Read the published TSV columns without copying or changing the lexicon."""
from __future__ import annotations
import csv
from dataclasses import dataclass
from pathlib import Path
from .normalizer import normalize_word

DEFAULT_DICTIONARY = (
    Path.home() / "Desktop" / "code" / "persian-lexicon-0.1.0" / "dist" / "persian-core.tsv"
)

@dataclass(frozen=True)
class Entry:
    word: str
    normalized: str
    frequency: int
    status: str


def load_dictionary(path: Path = DEFAULT_DICTIONARY) -> list[Entry]:
    entries: list[Entry] = []
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        required = {"word", "frequency_score", "status"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError(f"Expected TSV columns {sorted(required)}; found {reader.fieldnames}")
        for row in reader:
            word = (row.get("word") or "").strip()
            normalized = normalize_word(word)
            if not normalized:
                continue
            try:
                frequency = int(row.get("frequency_score") or 0)
            except ValueError:
                frequency = 0
            entries.append(Entry(word, normalized, frequency, row.get("status") or ""))
    if not entries:
        raise ValueError(f"No usable words found in {path}")
    return entries
