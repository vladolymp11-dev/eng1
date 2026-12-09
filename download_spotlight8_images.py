import download_spotlight3_images as grade3
import download_spotlight4_images as image_pipeline
import download_spotlight5_images as grade5
import download_spotlight6_images as grade6
import download_spotlight7_images as previous_grade
from spotlight8_common import (
    ATTRIBUTION_FILE,
    IMAGES_DIR,
    image_filename,
    load_words,
    unique_words,
)


SAFE_PICTOGRAMS: dict[str, str] = {
    "a bit": "1f4cf",
    "a piece of cake": "1f370",
    "acceptable": "1f44d",
    "acquaintance": "1f465",
    "accuse": "1f449",
    "aggressive": "1f621",
    "advise": "1f4ac",
    "approach": "1f463",
    "avoid": "26d4",
    "benefit": "1f44d",
    "bite": "1f36a",
    "blush": "1f60a",
    "bright": "1f4a1",
    "caring": "2764",
    "clench": "1f44a",
    "comfortable": "1f6cb",
    "confident": "1f60e",
    "conversation": "1f4ac",
    "develop": "1f4c8",
    "easy-going": "1f60e",
    "energy": "26a1",
    "eyebrow": "1f9d1",
    "fist": "1f44a",
    "flexible": "1f4aa",
    "furious": "1f621",
    "gesture": "1f44b",
    "impress": "1f929",
    "allergic": "1f927",
    "appealing": "1f60b",
    "baked": "1f373",
    "biscuit": "1f36a",
    "boiled": "1f372",
    "canteen": "1f37d",
    "creamy": "1f95b",
    "crisp": "1f35f",
    "delicious": "1f60b",
    "diet": "1f957",
    "fried": "1f373",
    "astronomy": "1f30c",
    "biology": "1f9ec",
    "chemistry": "2697",
    "computer science": "1f4bb",
    "ecology": "1f331",
    "economics": "1f4b9",
    "education": "1f393",
    "engineering": "1f6e0",
    "advertisement": "1f4e3",
    "appearance": "1f464",
    "classmate": "1f465",
    "curly": "1f9b1",
    "frizzy": "1f9b1",
    "confidence": "1f60e",
    "avalanche": "1f3d4",
    "bridge": "1f309",
    "collapsed": "1f4a5",
    "crack": "1f4a5",
    "cyclone": "1f300",
    "disaster": "1f4a5",
    "drought": "1f324",
    "drown": "1f30a",
    "earthquake": "1f30b",
    "emergency": "1f6a8",
    "flood": "1f30a",
    "habitat": "1f331",
    "hurricane": "1f300",
    "injury": "1fa79",
    "litter": "1f5d1",
    "backpacking": "1f97e",
    "be back on one`s feet": "1f9cd",
    "cuisine": "1f37d",
    "elk": "1f98c",
    "escape": "1f3c3",
    "excursion": "1f68c",
    "hostel": "1f3e8",
    "landmark": "1f5fd",
    "level": "1f4cf",
    "seaside": "1f3d6",
    "guided tour": "1f9ed",
    "baggage": "1f9f3",
    "delay": "23f3",
    "engine": "2699",
    "ferry": "26f4",
    "flat tyre": "1f6de",
    "download": "1f4e5",
    "edit": "270f",
    "file": "1f4c4",
    "gadget": "1f4f1",
    "games console": "1f3ae",
    "install": "1f527",
    "screen": "1f4fa",
    "text": "1f4f1",
    "chat online": "1f4ac",
    "addicted": "1f3ae",
    "axe": "1fa93",
    "bounce": "1f3d0",
    "competitor": "1f3c3",
    "dive": "1f93f",
    "entrant": "1f3c5",
    "equipment": "1f3bd",
    "flippers": "1f93f",
    "goal": "1f945",
    "hill": "1f3d4",
    "inflatable": "1f6df",
    "mountaineering": "1f9d7",
    "paragliding": "1fa81",
    "pastime": "1f3ae",
    "puck": "1f3d2",
    "rope": "1f517",
    "sandboarding": "1f3c2",
    "skydiving": "1fa82",
    "reindeer sledge": "1f6f7",
}
PREFER_PICTOGRAM: set[str] = set()
QUERY_OVERRIDES: dict[str, str] = {}
UNIT_THEME_FALLBACKS: tuple[tuple[str, str], ...] = (
    ("модуль 1", "1f465"),
    ("модуль 2", "1f354"),
    ("модуль 3", "1f52c"),
    ("модуль 4", "1f464"),
    ("модуль 5", "1f30d"),
    ("модуль 6", "1f5fa"),
    ("модуль 7", "1f4bb"),
    ("модуль 8", "1f3c6"),
    ("culture corner", "1f30d"),
    ("going green", "267b"),
    ("across the curriculum: pshe", "1f465"),
    ("across the curriculum: history", "1f3db"),
    ("across the curriculum: science", "1f52c"),
    ("across the curriculum: ict", "1f4bb"),
    ("appendix", "1f4d6"),
)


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


def class8_fallback_code(word: str, unit: str, translation: str = "") -> str:
    code = previous_grade.class7_fallback_code(word, unit, translation)
    if code != "1f4da" or word.casefold() in image_pipeline.SAFE_PICTOGRAMS:
        return code
    normalized_unit = unit.casefold().replace("ё", "е")
    for fragment, hinted_code in UNIT_THEME_FALLBACKS:
        if fragment in normalized_unit:
            return hinted_code
    return code


def main() -> None:
    image_pipeline.ATTRIBUTION_FILE = ATTRIBUTION_FILE
    image_pipeline.IMAGES_DIR = IMAGES_DIR
    image_pipeline.USER_AGENT = "Spotlight8AnkiVocabulary/1.0 (educational use)"
    image_pipeline.MAX_COMMONS_SEARCHES = None
    image_pipeline.SEARCH_DELAY_SECONDS = 1.0
    image_pipeline.image_filename = image_filename
    image_pipeline.load_words = load_words
    image_pipeline.unique_words = balanced_unique_words
    image_pipeline.fallback_code = class8_fallback_code
    image_pipeline.PHOTO_ONLY = True
    image_pipeline.PREFER_PICTOGRAM.clear()

    inherited_grade3 = dict(grade3.SAFE_PICTOGRAMS)
    inherited_grade3.update(image_pipeline.SAFE_PICTOGRAMS)
    image_pipeline.SAFE_PICTOGRAMS.update(inherited_grade3)
    for grade in (grade5, grade6, previous_grade):
        image_pipeline.SAFE_PICTOGRAMS.update(grade.SAFE_PICTOGRAMS)
    image_pipeline.SAFE_PICTOGRAMS.update(SAFE_PICTOGRAMS)

    for grade in (grade3, grade5, grade6, previous_grade):
        image_pipeline.PREFER_PICTOGRAM.update(grade.PREFER_PICTOGRAM)
    image_pipeline.PREFER_PICTOGRAM.update(PREFER_PICTOGRAM)
    image_pipeline.PREFER_PICTOGRAM.update(image_pipeline.SAFE_PICTOGRAMS)

    for grade in (grade3, grade5, grade6, previous_grade):
        image_pipeline.QUERY_OVERRIDES.update(grade.QUERY_OVERRIDES)
    image_pipeline.QUERY_OVERRIDES.update(QUERY_OVERRIDES)

    image_pipeline.main()


if __name__ == "__main__":
    main()
