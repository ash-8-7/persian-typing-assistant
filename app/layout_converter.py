"""Convert text typed with the English layout into the user's Persian mapping."""

ENGLISH_LAYOUT = r"qwertyuiop[]asdfghjkl;'\zxcvbnm,./"
PERSIAN_LAYOUT = "ضصثقفغعهخحجچشسیبلاتنمکگپظطزرذدئو./"

if len(ENGLISH_LAYOUT) != len(PERSIAN_LAYOUT):
    raise RuntimeError("Keyboard layout rows must contain the same number of keys")

KEY_MAP: dict[str, str] = dict(zip(ENGLISH_LAYOUT, PERSIAN_LAYOUT))

def convert_text(text: str, mapping: dict[str, str] | None = None) -> str:
    mapping = KEY_MAP if mapping is None else mapping
    return "".join(mapping.get(char, mapping.get(char.lower(), char)) for char in text)
