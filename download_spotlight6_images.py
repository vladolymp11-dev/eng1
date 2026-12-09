import download_spotlight4_images as image_pipeline
import download_spotlight5_images as previous_grade
from spotlight6_common import (
    ATTRIBUTION_FILE,
    IMAGES_DIR,
    image_filename,
    load_words,
    unique_words,
)


SAFE_PICTOGRAMS: dict[str, str] = {
    "again": "1f501",
    "afternoon": "1f306",
    "be late": "23f0",
    "body": "1f9cd",
    "cartoon": "1f3ac",
    "day off": "1f3d6",
    "add": "2795",
    "fairy tale": "1f9da",
    "family crest": "1f6e1",
    "in the street": "1f6e3",
    "knew": "1f9e0",
    "midnight": "1f319",
    "noon": "1f31e",
    "reptile": "1f98e",
    "scene": "1f3ad",
    "surname": "1f4db",
    "take away": "2796",
    "title": "1f4f0",
    "by himself": "1f9d1",
    "cheer": "1f389",
    "dance on the toes": "1f483",
    "poor": "1f61f",
    "shout": "1f4e3",
    "alright": "1f44d",
    "be careful": "26a0",
    "catch": "1f932",
    "picnic": "1f37d",
    "prize": "1f3c6",
    "silly": "1f921",
    "winner": "1f947",
    "christmas carol": "1f3b6",
    "christmas pudding": "1f36e",
    "next year": "1f4c5",
    "smell": "1f443",
    "wish": "1f31f",
    "come to mind": "1f4ad",
    "nursery school": "1f3eb",
    "breakfast": "1f950",
    "teatime": "1f375",
    "electrical item": "1f50c",
    "superstore": "1f3ec",
    "farm": "1f404",
    "sack race": "1f3c3",
    "three-legged": "1f9b5",
    "owner": "1f9d1",
    "sail": "26f5",
    "sailor": "1f6a2",
    "spinach": "1f96c",
    "canteen": "1f37d",
    "handicraft": "1f3a8",
    "lesson": "1f4da",
    "nature study": "1f52c",
    "reading": "1f4d6",
    "cousin": "1f46a",
    "for short": "1f4db",
    "uncle": "1f468",
    "flavour": "1f445",
    "scream": "1f631",
    "grandparent": "1f46b",
    "granddaughter": "1f467",
    "actor": "1f3ad",
    "hippo": "1f99b",
    "pigeon": "1f54a",
    "pony": "1f434",
    "trick": "1fa84",
    "composer": "1f3bc",
    "past": "23ea",
    "poet": "1f4dc",
    "such as": "1f4cb",
    "writer": "270d",
    "drama class": "1f3ad",
    "judo": "1f94b",
    "karate": "1f94b",
    "put on a play": "1f3ad",
    "are you ready?": "2705",
    "change seats": "1fa91",
    "clap your hands": "1f44f",
    "get ready": "1f3c1",
    "pick a card": "1f0cf",
    "present it to the class": "1f3eb",
    "show your photos to the class": "1f4f7",
    "stamp your feet": "1f463",
    "try again": "1f501",
    "well done!": "1f3c6",
    "what`s the matter?": "2753",
    "what`s wrong?": "274c",
    "work in pairs": "1f46b",
}
PREFER_PICTOGRAM: set[str] = {
    "again",
    "afternoon",
    "be late",
    "behind",
    "big brother",
    "body",
    "cartoon",
    "crawl",
    "day off",
    "eighteen",
}
QUERY_OVERRIDES: dict[str, str] = {}


def balanced_unique_words(entries: list[dict[str, object]]) -> list[str]:
    words = unique_words(entries)
    first_unit = {}
    for entry in entries:
        first_unit.setdefault(str(entry["word"]).casefold(), int(entry["unit_index"]))

    by_unit: dict[int, list[str]] = {}
    for word in words:
        by_unit.setdefault(first_unit[word.casefold()], []).append(word)

    result = []
    longest = max((len(unit_words) for unit_words in by_unit.values()), default=0)
    for word_index in range(longest):
        for unit_words in by_unit.values():
            if word_index < len(unit_words):
                result.append(unit_words[word_index])
    return result


def class6_fallback_code(word: str, unit: str, translation: str = "") -> str:
    return previous_grade.class5_fallback_code(word, unit, translation)


def main() -> None:
    image_pipeline.ATTRIBUTION_FILE = ATTRIBUTION_FILE
    image_pipeline.IMAGES_DIR = IMAGES_DIR
    image_pipeline.USER_AGENT = "Spotlight6AnkiVocabulary/1.0 (educational use)"
    image_pipeline.MAX_COMMONS_SEARCHES = None
    image_pipeline.SEARCH_DELAY_SECONDS = 1.0
    image_pipeline.image_filename = image_filename
    image_pipeline.load_words = load_words
    image_pipeline.unique_words = balanced_unique_words
    image_pipeline.fallback_code = class6_fallback_code
    image_pipeline.PHOTO_ONLY = True
    image_pipeline.PREFER_PICTOGRAM.clear()
    image_pipeline.SAFE_PICTOGRAMS.update(previous_grade.SAFE_PICTOGRAMS)
    image_pipeline.SAFE_PICTOGRAMS.update(SAFE_PICTOGRAMS)
    image_pipeline.PREFER_PICTOGRAM.update(previous_grade.PREFER_PICTOGRAM)
    image_pipeline.PREFER_PICTOGRAM.update(PREFER_PICTOGRAM)
    image_pipeline.PREFER_PICTOGRAM.update(image_pipeline.SAFE_PICTOGRAMS)
    image_pipeline.QUERY_OVERRIDES.update(previous_grade.QUERY_OVERRIDES)
    image_pipeline.QUERY_OVERRIDES.update(QUERY_OVERRIDES)
    image_pipeline.main()


if __name__ == "__main__":
    main()
