import json
import os
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
# Optional overrides let CI build an isolated candidate without touching the
# production vocabulary or media directories.
WORDS_FILE = Path(os.environ.get("SPOTLIGHT6_WORDS_FILE", ROOT / "words_class6.json"))
MEDIA_ROOT = Path(os.environ.get("SPOTLIGHT6_MEDIA_ROOT", ROOT / "media" / "class6"))
AUDIO_DIR = MEDIA_ROOT / "audio"
IMAGES_DIR = MEDIA_ROOT / "images"
ATTRIBUTION_FILE = MEDIA_ROOT / "image_attribution.json"
OUTPUT_APKG = ROOT / "Spotlight_6_Class.apkg"


def load_words() -> list[dict[str, object]]:
    entries = json.loads(WORDS_FILE.read_text(encoding="utf-8"))
    if not isinstance(entries, list):
        raise ValueError(f"{WORDS_FILE.name} must contain a list")
    return entries


def word_slug(word: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", word.casefold()).strip("_")
    if not slug:
        raise ValueError(f"Cannot create a media filename for {word!r}")
    return slug


def unique_words(entries: list[dict[str, object]]) -> list[str]:
    words_by_slug: dict[str, str] = {}
    for entry in entries:
        word = str(entry["word"]).strip()
        slug = word_slug(word)
        previous = words_by_slug.get(slug)
        if previous is not None and previous.casefold() != word.casefold():
            raise ValueError(
                f"Media filename collision between {previous!r} and {word!r}"
            )
        words_by_slug.setdefault(slug, word)
    return list(words_by_slug.values())


def audio_filename(word: str) -> str:
    return f"spotlight6_{word_slug(word)}.mp3"


def image_filename(word: str) -> str:
    return f"spotlight6_{word_slug(word)}.jpg"
