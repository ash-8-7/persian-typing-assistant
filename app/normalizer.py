"""Orthographic normalization for Persian word lookup."""
import re
import unicodedata

_TRANSLATION = str.maketrans({"ك": "ک", "ي": "ی", "ى": "ی", "ۀ": "هٔ"})
_MARKS = re.compile(r"[\u064b-\u065f\u0670\u0640]")
_SPACES = re.compile(r"\s+")


def normalize_text(value: str) -> str:
    value = unicodedata.normalize("NFC", value).translate(_TRANSLATION)
    value = _MARKS.sub("", value).replace("\u200c", " ")
    return _SPACES.sub(" ", value).strip()


def normalize_word(value: str) -> str:
    return normalize_text(value).replace(" ", "")
