"""Project settings. Change these values to customize the first version."""
import os
from pathlib import Path

SUGGESTION_LIMIT = 10  # 1..20
DEBOUNCE_MS = 140
MANUAL_SEARCH_HOTKEY = "<ctrl>+<shift>+f"
DEFAULT_DICTIONARY_PATH = (
    Path.home() / "Desktop" / "code" / "persian-lexicon-0.1.0" / "dist" / "persian-core.tsv"
)
DICTIONARY_PATH = Path(os.environ.get("PERSIAN_LEXICON_PATH", str(DEFAULT_DICTIONARY_PATH))).expanduser()
