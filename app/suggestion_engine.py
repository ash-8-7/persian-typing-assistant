"""Fast fuzzy lookup with RapidFuzz's Damerau-Levenshtein similarity."""
from rapidfuzz import process
from rapidfuzz.distance import DamerauLevenshtein
from .dictionary_loader import Entry
from .normalizer import normalize_word

class SuggestionEngine:
    def __init__(self, entries: list[Entry]):
        self.entries = entries
        self._by_normalized: dict[str, Entry] = {}
        for entry in entries:
            self._by_normalized.setdefault(entry.normalized, entry)
        self._choices = list(self._by_normalized)

    def suggest(self, query: str, limit: int = 10) -> list[str]:
        query = normalize_word(query)
        if not query or not 1 <= limit <= 20:
            return []
        threshold = 66 if len(query) <= 4 else 58
        found = process.extract(
            query, self._choices,
            scorer=DamerauLevenshtein.normalized_similarity,
            score_cutoff=threshold / 100,
            limit=max(limit * 4, limit),
        )
        ranked = []
        for normalized, score, _ in found:
            entry = self._by_normalized[normalized]
            ranked.append((score, entry.frequency, entry.status == "core", entry.word))
        ranked.sort(key=lambda item: (-item[0], -item[1], -int(item[2]), item[3]))
        return [item[3] for item in ranked[:limit]]
