import io
import json
import os
import re
import time
from pathlib import Path
from urllib.parse import quote

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from PIL import Image, ImageDraw, ImageFont, UnidentifiedImageError

from spotlight4_common import (
    ATTRIBUTION_FILE,
    IMAGES_DIR,
    image_filename,
    load_words,
    unique_words,
)


WIKIMEDIA_API = "https://commons.wikimedia.org/w/api.php"
TWEMOJI_URL = (
    "https://raw.githubusercontent.com/twitter/twemoji/master/assets/72x72/{code}.png"
)
USER_AGENT = "Spotlight4AnkiVocabulary/1.0 (educational use)"
MAX_COMMONS_SEARCHES: int | None = None
PHOTO_ONLY = os.getenv("SPOTLIGHT_PHOTO_ONLY") == "1"
SEARCH_DELAY_SECONDS = 0.75
STOP_WORDS = {
    "a", "an", "and", "at", "back", "be", "for", "from", "he", "him", "how",
    "i", "in", "it", "my", "of", "on", "or", "out", "she", "the", "their",
    "they", "to", "up", "we", "you",
}

SAFE_PICTOGRAMS = {
    "activity": "1f3c3",
    "back together": "1f91d",
    "feel": "1f60a",
    "easy": "1f44c",
    "hope": "1f31f",
    "join": "1f91d",
    "remember": "1f9e0",
    "same": "1f46f",
    "friendly": "1f917",
    "glove": "1f9e4",
    "hairbrush": "1f487",
    "key": "1f511",
    "kind": "1f917",
    "mobile phone": "1f4f1",
    "roller blades": "1f6fc",
    "slim": "1f9cd",
    "sporty": "1f3c3",
    "vet": "1f415",
    "watch": "231a",
    "what does he look like?": "1f9d1",
    "what`s he like?": "1f9d1",
    "best friend": "1f46b",
    "both": "1f46f",
    "crew": "1f6a2",
    "dive": "1f93f",
    "glue": "1f9f4",
    "play the violin": "1f3bb",
    "plump": "1f9cd",
    "quite": "1f44d",
    "skate": "26f8",
    "ski": "1f3bf",
    "sound": "1f50a",
    "stick together": "1f91d",
    "surf": "1f3c4",
    "always": "1f501",
    "bake": "1f9c1",
    "baker": "1f9d1",
    "baker`s": "1f3ea",
    "carry": "1f4e6",
    "clean": "1f9f9",
    "curtain": "1fa91",
    "fix": "1f527",
    "garage": "1f3e0",
    "go shopping": "1f6cd",
    "greengrocer": "1f6d2",
    "greengrocer`s": "1f6d2",
    "hospital": "1f3e5",
    "injection": "1f489",
    "mechanic": "1f527",
    "never": "1f6ab",
    "nurse": "1f469-200d-2695-fe0f",
    "play sports": "1f3c5",
    "post office": "1f3e4",
    "postman": "1f4ee",
    "serve": "1f37d",
    "sick": "1f912",
    "sometimes": "1f570",
    "station": "1f689",
    "usually": "1f4c5",
    "waiter": "1f482",
    "wake up": "23f0",
    "wash the dishes": "1f9fc",
    "free time": "1f3d6",
    "meal": "1f37d",
    "month": "1f4c5",
    "parcel": "1f4e6",
    "pay": "1f4b3",
    "police officer": "1f46e",
    "polite": "1f64f",
    "postcard": "1f4ec",
    "sports centre": "1f3df",
    "surprise": "1f381",
    "wait": "23f3",
    "week": "1f4c6",
    "whistle": "1f4e3",
    "it`s your turn": "1f449",
    "make sure": "1f50d",
    "pass": "1f91d",
    "put": "1f4e5",
    "tasty": "1f60b",
    "treat": "1f370",
    "taste": "1f60b",
    "world": "1f30d",
    "lazy": "1f634",
    "lunchtime": "1f37d",
    "zoo": "1f99b",
    "a whale of a time": "1f389",
    "amazing": "1f929",
    "carnivore": "1f43b",
    "herbivore": "1f98c",
    "omnivore": "1f437",
    "journey": "1f5fa",
    "passport": "1f6c2",
    "rubbish": "1f5d1",
    "suitcase": "1f9f3",
    "ticket": "1f3ab",
    "delicious": "1f60b",
    "yesterday": "1f4c6",
    "angry": "1f620",
    "bored": "1f971",
    "dream": "1f4ad",
    "calendar": "1f4c5",
    "dancer": "1f483",
    "scared": "1f628",
    "tired": "1f634",
    "finish line": "1f3c1",
    "soon": "23f3",
    "discover": "1f50e",
    "funfair": "1f3a1",
    "loud": "1f50a",
    "shy": "1f633",
    "go camping": "1f3d5",
    "go to the lake": "1f30a",
    "go to the mountains": "26f0",
    "go to the seaside": "1f3d6",
    "boots": "1f462",
    "cloudy": "2601",
    "rainy": "1f327",
    "sleeping bag": "1f6cc",
    "sunglasses": "1f576",
    "swimming trunks": "1f3ca",
    "swimsuit": "1f459",
    "tent": "26fa",
    "break a rule": "1f6ab",
    "check": "2611",
    "curl": "1f9b1",
    "fair": "2696",
    "golden": "1f31f",
    "horrid": "1f631",
    "in a hurry": "1f3c3",
    "inside": "1f6aa",
    "knock": "1f6aa",
    "luck": "1f340",
    "mistake": "274c",
    "naughty": "1f61c",
    "never mind": "1f44c",
    "on my way": "1f6b6",
    "outside": "1f3e1",
    "porridge": "1f963",
    "remind": "1f514",
    "return": "1f519",
    "share": "1f91d",
    "soft": "1f9f8",
    "tune": "1f3b5",
    "worry": "1f61f",
    "for a while": "23f3",
    "is called": "1f4ac",
    "project": "1f4bb",
    "almost": "1f3af",
    "at least": "1f4ca",
    "simple": "1f44c",
    "fun-loving": "1f389",
    "hug": "1f917",
    "balloon": "1f388",
    "birthday boy": "1f382",
    "birthday girl": "1f382",
    "fleece": "1f9e5",
    "pull down": "1f3d7",
    "brilliant": "1f4a1",
    "it is worth it": "1f4b0",
    "ride": "1f3a2",
    "rollercoaster": "1f3a2",
    "theme park": "1f3a1",
    "young": "1f476",
    "rest": "1f6cc",
    "sandy": "1f3d6",
    "busy": "1f3c3",
    "celebrate": "1f389",
    "hate": "1f494",
    "hungry": "1f924",
    "programme": "1f4fa",
    "scary film": "1f47b",
    "resolution": "1f4dd",
    "throw": "1f3af",
    "sight": "1f441",
    "astronaut": "1f9d1-200d-1f680",
    "scientist": "1f9d1-200d-2695-fe0f",
    "spaceship": "1f680",
    "cheap": "1f4b0",
    "hiking": "1f6b6",
    "last a long time": "231b",
    "adopt": "1f46a",
    "donate": "1f4b8",
    "national park": "1f3de",
    "raise": "1f4c8",
    "reserve": "1f3de",
    "save": "1f4be",
    "carnival": "1f3aa",
    "competition": "1f3c6",
    "decoration": "1f388",
    "fireworks": "1f386",
    "parade": "1f38a",
    "street performer": "1f3ad",
    "character": "1f4da",
    "thief": "1f575",
    "diploma": "1f393",
    "performance": "1f3ad",
    "travel": "1f30d",
    "diary": "1f4d4",
    "bon voyage!": "1f6eb",
    "congratulations!": "1f389",
    "excuse me, where`s... ?": "1f5fa",
    "happy new year!": "1f386",
    "nice to meet you": "1f91d",
    "see you later": "1f44b",
    "thank you": "1f64f",
    "you`re welcome": "1f44c",
    "april": "1f4c5",
    "august": "1f4c5",
    "december": "1f4c5",
    "february": "1f4c5",
    "january": "1f4c5",
    "july": "1f4c5",
    "june": "1f4c5",
    "march": "1f4c5",
    "may": "1f4c5",
    "november": "1f4c5",
    "october": "1f4c5",
    "september": "1f4c5",
    "eighty": "1f522",
    "hundred": "1f522",
    "ninety": "1f522",
    "seventy": "1f522",
    "sixty": "1f522",
    "first": "1f947",
    "second": "1f948",
    "third": "1f949",
    "camera": "1f4f7",
    "cd": "1f4bf",
    "guitar": "1f3b8",
    "badminton": "1f3f8",
    "baseball": "26be",
    "doctor": "1f468-200d-2695-fe0f",
    "hockey": "1f3d2",
    "volleyball": "1f3d0",
    "basket": "1f9fa",
    "beans": "1fad8",
    "butter": "1f9c8",
    "coconut": "1f965",
    "flour": "1f35e",
    "lemon": "1f34b",
    "mango": "1f96d",
    "olive oil": "1f6e2",
    "pepper": "1fad1",
    "pineapple": "1f34d",
    "salt": "1f9c2",
    "sugar": "1f36c",
    "tomato": "1f345",
    "bar": "1f36b",
    "barbecue": "1f373",
    "beef": "1f969",
    "bottle": "1f37e",
    "carton": "1f9c3",
    "cherry": "1f352",
    "cookie": "1f36a",
    "dairy": "1f95b",
    "french fries": "1f35f",
    "jar": "1f3fa",
    "kilo": "2696",
    "lamb": "1f411",
    "loaf": "1f35e",
    "onion": "1f9c5",
    "packet": "1f4e6",
    "paella": "1f958",
    "snack": "1f36a",
    "sushi": "1f363",
    "tin": "1f96b",
    "yogurt": "1f95b",
    "cookery book": "1f4d6",
    "giraffe": "1f992",
    "seal": "1f9ad",
    "cuckoo": "1f426",
    "elephant seal": "1f9ad",
    "panda": "1f43c",
    "plant": "1f331",
    "hare": "1f407",
    "beanstalk": "1f331",
    "bumblebee": "1f41d",
    "saxophone": "1f3b7",
    "camel": "1f42b",
    "dinosaur": "1f996",
    "drum": "1f941",
    "trumpet": "1f3ba",
    "coliseum": "1f3db",
    "flippers": "1f3ca",
    "mine": "1f448",
    "oats": "1f33e",
    "pot": "1f373",
    "wood": "1f333",
    "capital": "1f3d9",
    "bread pudding": "1f35e",
    "dessert": "1f370",
    "dinner": "1f37d",
    "follow": "1f6b6",
    "ingredients": "1f372",
    "jam tart": "1f967",
    "lemon meringue": "1f967",
    "river": "1f30a",
    "bark": "1f415",
    "fast food": "1f354",
    "kitten": "1f408",
    "april fool`s day": "1f921",
    "church": "26ea",
    "millionaire": "1f4b0",
    "monument": "1f5fd",
    "oval": "1f7e0",
    "bison": "1f9a3",
    "geese": "1f986",
    "wolf": "1f43a",
    "pancake": "1f95e",
    "athens": "1f3db",
    "florida": "1f3d9",
    "london": "1f3f0",
    "madrid": "1f3d9",
    "moscow": "1f3f0",
    "paris": "1f5fc",
    "rome": "1f3db",
}

PREFER_PICTOGRAM = {
    "activity", "back together", "feel", "hope", "join", "remember", "same",
    "friendly", "kind", "slim", "sporty", "what does he look like?",
    "what`s he like?", "both", "quite", "sound", "always", "never",
    "sometimes", "usually", "it`s your turn", "make sure", "easy",
    "tasty", "treat", "taste", "lazy", "a whale of a time", "amazing",
    "carnivore", "herbivore", "omnivore", "journey", "yesterday", "angry",
    "bored", "dream", "scared", "tired",
    "soon", "discover", "loud", "shy", "cloudy", "rainy", "break a rule",
    "check", "fair", "golden", "horrid", "in a hurry", "inside", "luck",
    "mistake", "naughty", "never mind", "on my way", "outside", "remind",
    "share", "soft", "worry", "for a while", "is called", "almost",
    "at least", "simple", "fun-loving", "brilliant", "it is worth it",
    "young", "sandy", "busy", "celebrate", "hate", "hungry", "resolution",
    "last a long time", "cheap", "adopt", "donate", "raise", "save",
    "competition", "character", "performance", "travel",
    "australia", "canada", "china", "england", "france", "germany",
    "greece", "ireland", "italy", "italian", "japan", "japanese",
    "mexico", "new zealand", "poland", "portugal", "russia", "russian",
    "scotland", "spain", "turkey", "april", "august", "december",
    "february", "january", "july", "june", "march", "may", "november",
    "october", "september", "eighty", "hundred", "ninety", "seventy",
    "sixty", "first", "second", "third", "roller blades", "skate",
    "plump", "stick together", "mobile phone", "free time", "month", "parcel",
    "pay", "polite", "put", "project", "follow", "tune", "rest",
    "april fool`s day", "throw", "scary film", "kitten", "wolf", "madrid",
    "moscow", "paris", "bon voyage!", "congratulations!", "excuse me, where`s... ?",
    "happy new year!", "whistle", "mine", "return", "go camping", "kilo",
    "loaf", "packet",
}

QUERY_OVERRIDES = {
    "baker`s": "bakery shop",
    "greengrocer": "greengrocer shop fruit vegetables",
    "greengrocer`s": "greengrocer shop fruit vegetables",
    "post": "post office building",
    "station": "railway station",
    "seal": "seal animal",
    "elephant seal": "elephant seal animal",
    "plant": "plant flower",
    "pass": "pass object hand",
    "turkey": "turkey bird",
    "church": "church building",
    "sight": "landmark tourist attraction",
    "reserve": "nature reserve landscape",
    "capital": "capital city skyline",
    "china": "China country flag",
    "first": "first place medal",
    "second": "second place medal",
    "third": "third place medal",
    "beans": "beans food",
    "bar": "chocolate bar",
    "bottle": "bottle",
    "carton": "carton milk",
    "jar": "glass jar",
    "tin": "tin can",
}

FLAG_CODES = {
    "australia": "1f1e6-1f1fa",
    "canada": "1f1e8-1f1e6",
    "china": "1f1e8-1f1f3",
    "england": "1f3f4-e0067-e0062-e0065-e006e-e0067-e007f",
    "france": "1f1eb-1f1f7",
    "germany": "1f1e9-1f1ea",
    "greece": "1f1ec-1f1f7",
    "ireland": "1f1ee-1f1ea",
    "italy": "1f1ee-1f1f9",
    "japan": "1f1ef-1f1f5",
    "mexico": "1f1f2-1f1fd",
    "new zealand": "1f1f3-1f1ff",
    "poland": "1f1f5-1f1f1",
    "portugal": "1f1f5-1f1f9",
    "russia": "1f1f7-1f1fa",
    "scotland": "1f3f4-e0067-e0062-e0073-e0063-e0074-e007f",
    "spain": "1f1ea-1f1f8",
    "turkey": "1f1f9-1f1f7",
}


def tokens(value: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", value.casefold())) - STOP_WORDS


def candidate_score(word: str, result: dict[str, object]) -> float:
    word_tokens = tokens(word)
    if not word_tokens:
        return 0
    title = str(result.get("title") or "")
    title_tokens = tokens(title)
    tags_value = result.get("tags") or []
    tag_names = [
        str(tag.get("name", "")) if isinstance(tag, dict) else str(tag)
        for tag in tags_value
    ]
    tag_tokens = tokens(" ".join(tag_names))

    def matches(token: str, candidates: set[str]) -> bool:
        variants = {token, f"{token}s", f"{token}es"}
        if token.endswith("y") and len(token) > 2:
            variants.add(f"{token[:-1]}ies")
        return bool(variants & candidates)

    title_matches = {
        token for token in word_tokens if matches(token, title_tokens)
    }
    tag_matches = {token for token in word_tokens if matches(token, tag_tokens)}
    score = 2.2 * (len(title_matches) / len(word_tokens))
    score += 0.35 * len(title_matches) + 0.12 * len(tag_matches)
    if " ".join(word.casefold().split()) in " ".join(title.casefold().split()):
        score += 1.2
    return score


def plain_text(value: object) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]*>", " ", str(value or ""))).strip()


def allowed_commons_license(value: str) -> bool:
    normalized = value.casefold()
    if re.search(r"\b(?:nc|nd)\b", normalized):
        return False
    return (
        "cc by" in normalized
        or "cc0" in normalized
        or "public domain" in normalized
        or normalized in {"pd", "pdm"}
    )


def search_wikimedia(
    session: requests.Session, word: str
) -> list[dict[str, object]]:
    response = session.get(
        WIKIMEDIA_API,
        params={
            "action": "query",
            "format": "json",
            "generator": "search",
            "gsrsearch": f"filetype:bitmap {QUERY_OVERRIDES.get(word.casefold(), word)}",
            "gsrnamespace": 6,
            "gsrlimit": 30,
            "prop": "imageinfo|categories",
            "iiprop": "url|extmetadata|size",
            "iiurlwidth": 720,
            "cllimit": 20,
        },
        timeout=30,
    )
    response.raise_for_status()
    pages = response.json().get("query", {}).get("pages", {}).values()
    results = []
    for page in pages:
        image_info = (page.get("imageinfo") or [{}])[0]
        metadata = image_info.get("extmetadata") or {}
        license_name = plain_text(
            (metadata.get("LicenseShortName") or {}).get("value")
        )
        width, height = int(image_info.get("width") or 0), int(
            image_info.get("height") or 0
        )
        if not allowed_commons_license(license_name) or width < 160 or height < 120:
            continue
        page_title = str(page.get("title") or "")
        categories = [
            str(category.get("title") or "").removeprefix("Category:")
            for category in page.get("categories", [])
        ]
        results.append(
            {
                "title": page_title.removeprefix("File:"),
                "creator": plain_text((metadata.get("Artist") or {}).get("value"))[:300],
                "tags": categories,
                "url": image_info.get("url", ""),
                "download_url": image_info.get("thumburl") or image_info.get("url", ""),
                "landing_page": (
                    "https://commons.wikimedia.org/wiki/"
                    + quote(page_title.replace(" ", "_"), safe=":")
                ),
                "license": license_name,
                "license_url": plain_text(
                    (metadata.get("LicenseUrl") or {}).get("value")
                ),
                "width": width,
                "height": height,
            }
        )
    return results


def fetch_photo(
    session: requests.Session, result: dict[str, object], output: Path
) -> None:
    url = str(result.get("download_url") or result.get("url") or "")
    if not url.startswith("https://"):
        raise ValueError(f"Unexpected image URL: {url!r}")
    response = session.get(url, timeout=30)
    response.raise_for_status()
    with Image.open(io.BytesIO(response.content)) as source:
        image = source.convert("RGB")
        image.thumbnail((720, 720), Image.Resampling.LANCZOS)
        image.save(output, format="JPEG", quality=86, optimize=True)


def fetch_emoji(session: requests.Session, code: str) -> Image.Image | None:
    response = session.get(TWEMOJI_URL.format(code=code), timeout=20)
    if response.status_code == 404:
        return None
    response.raise_for_status()
    try:
        with Image.open(io.BytesIO(response.content)) as image:
            return image.convert("RGBA")
    except UnidentifiedImageError:
        return None


def load_font(size: int) -> ImageFont.ImageFont:
    for font_path in (
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/segoeui.ttf",
    ):
        try:
            return ImageFont.truetype(font_path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if current and draw.textbbox((0, 0), candidate, font=font)[2] > 560:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines or [text]


def fallback_code(word: str, unit: str, translation: str = "") -> str:
    normalized = word.casefold()
    if normalized in FLAG_CODES:
        return FLAG_CODES[normalized]
    if normalized in {
        "italian", "japanese", "russian",
    }:
        return {
            "italian": FLAG_CODES["italy"],
            "japanese": FLAG_CODES["japan"],
            "russian": FLAG_CODES["russia"],
        }[normalized]
    return SAFE_PICTOGRAMS.get(normalized) or (
        "1f4d6"
        if "cultural" in unit.casefold() or "useful english" in unit.casefold()
        else "1f4da"
    )


def create_pictogram(
    session: requests.Session, word: str, translation: str, unit: str, output: Path
) -> tuple[str, str | None]:
    canvas = Image.new("RGB", (640, 480), "#f6f9fc")
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle(
        (24, 24, 616, 456), radius=28, fill="white", outline="#d8e2ee", width=3
    )
    code = fallback_code(word, unit, translation)
    emoji: Image.Image | None = None
    normalized_word = word.casefold()
    custom_pictograms = {
        "oval", "whistle", "blackboard", "fridge", "wardrobe", "mud", "grey",
        "opposite", "behind", "big brother", "body", "crawl", "eighteen",
    }
    if normalized_word == "oval":
        draw.ellipse((230, 85, 410, 245), fill="#f3a712", outline="#1a5fb4", width=5)
        method, source_url = "local_pictogram", None
    elif normalized_word == "whistle":
        draw.rounded_rectangle(
            (238, 118, 386, 198), radius=28, fill="#dbe4ec", outline="#52616b", width=5
        )
        draw.polygon(
            ((354, 136), (425, 92), (442, 111), (384, 163)),
            fill="#dbe4ec",
            outline="#52616b",
        )
        draw.arc((400, 55, 472, 128), start=200, end=310, fill="#1a5fb4", width=5)
        draw.arc((426, 40, 510, 124), start=200, end=310, fill="#1a5fb4", width=5)
        method, source_url = "local_pictogram", None
    elif normalized_word == "blackboard":
        draw.rounded_rectangle(
            (155, 72, 485, 248),
            radius=12,
            fill="#2f6b4f",
            outline="#795548",
            width=14,
        )
        draw.line((205, 124, 350, 124), fill="#f7f5e8", width=7)
        draw.text(
            (320, 185), "A + B", anchor="mm", fill="#f7f5e8", font=load_font(42)
        )
        draw.rectangle((235, 250, 405, 268), fill="#c8a373")
        method, source_url = "local_pictogram", None
    elif normalized_word == "fridge":
        draw.rounded_rectangle(
            (235, 65, 405, 270),
            radius=14,
            fill="#edf2f5",
            outline="#7b8790",
            width=6,
        )
        draw.line((238, 155, 402, 155), fill="#7b8790", width=5)
        draw.line((375, 92, 375, 135), fill="#52616b", width=7)
        draw.line((375, 176, 375, 242), fill="#52616b", width=7)
        method, source_url = "local_pictogram", None
    elif normalized_word == "wardrobe":
        draw.rounded_rectangle(
            (215, 65, 425, 270),
            radius=10,
            fill="#b98252",
            outline="#704c32",
            width=6,
        )
        draw.line((320, 70, 320, 265), fill="#704c32", width=5)
        draw.ellipse((300, 150, 312, 162), fill="#f2d5a5")
        draw.ellipse((328, 150, 340, 162), fill="#f2d5a5")
        method, source_url = "local_pictogram", None
    elif normalized_word == "mud":
        draw.ellipse((200, 150, 440, 250), fill="#795548", outline="#5d4037", width=5)
        draw.ellipse((240, 110, 340, 200), fill="#795548", outline="#5d4037", width=4)
        draw.ellipse((330, 125, 410, 200), fill="#795548", outline="#5d4037", width=4)
        draw.ellipse((275, 175, 315, 188), fill="#a1887f")
        method, source_url = "local_pictogram", None
    elif normalized_word == "grey":
        draw.ellipse((230, 85, 410, 245), fill="#9e9e9e", outline="#616161", width=5)
        method, source_url = "local_pictogram", None
    elif normalized_word == "opposite":
        draw.line((245, 125, 410, 125), fill="#1a5fb4", width=14)
        draw.polygon(
            ((410, 125), (378, 99), (378, 151)), fill="#1a5fb4"
        )
        draw.line((395, 205, 230, 205), fill="#27ae60", width=14)
        draw.polygon(
            ((230, 205), (262, 179), (262, 231)), fill="#27ae60"
        )
        method, source_url = "local_pictogram", None
    elif normalized_word == "behind":
        draw.ellipse((392, 78, 458, 144), fill="#f2a65a", outline="#52616b", width=4)
        draw.rounded_rectangle(
            (397, 140, 453, 244), radius=20, fill="#f2a65a", outline="#52616b", width=4
        )
        draw.line((410, 232, 396, 268), fill="#52616b", width=8)
        draw.line((440, 232, 454, 268), fill="#52616b", width=8)
        draw.rounded_rectangle(
            (205, 145, 430, 270), radius=14, fill="#4a90d9", outline="#1a5fb4", width=6
        )
        method, source_url = "local_pictogram", None
    elif normalized_word == "body":
        draw.ellipse((275, 62, 365, 152), fill="#f2a65a", outline="#52616b", width=5)
        draw.rounded_rectangle(
            (260, 145, 380, 250), radius=30, fill="#4a90d9", outline="#1a5fb4", width=5
        )
        draw.line((270, 165, 220, 230), fill="#4a90d9", width=20)
        draw.line((370, 165, 420, 230), fill="#4a90d9", width=20)
        draw.line((290, 240, 275, 280), fill="#52616b", width=18)
        draw.line((350, 240, 365, 280), fill="#52616b", width=18)
        method, source_url = "local_pictogram", None
    elif normalized_word == "crawl":
        draw.ellipse((420, 112, 482, 174), fill="#f2a65a", outline="#52616b", width=4)
        draw.ellipse((460, 132, 468, 140), fill="#1f2937")
        draw.rounded_rectangle(
            (260, 145, 440, 215), radius=30, fill="#4a90d9", outline="#1a5fb4", width=5
        )
        draw.line((400, 200, 425, 252), fill="#f2a65a", width=16)
        draw.line((435, 200, 460, 245), fill="#f2a65a", width=16)
        draw.line((295, 200, 270, 238), fill="#f2a65a", width=16)
        draw.line((320, 205, 310, 252), fill="#f2a65a", width=16)
        draw.line((220, 258, 490, 258), fill="#8b9aaa", width=5)
        method, source_url = "local_pictogram", None
    elif normalized_word == "big brother":
        draw.ellipse((215, 72, 275, 132), fill="#4a90d9", outline="#52616b", width=4)
        draw.rounded_rectangle(
            (200, 130, 290, 242), radius=22, fill="#4a90d9", outline="#52616b", width=4
        )
        draw.line((222, 235, 208, 272), fill="#52616b", width=8)
        draw.line((268, 235, 282, 272), fill="#52616b", width=8)
        draw.ellipse((393, 126, 439, 172), fill="#f2a65a", outline="#52616b", width=4)
        draw.rounded_rectangle(
            (382, 170, 450, 245), radius=18, fill="#f2a65a", outline="#52616b", width=4
        )
        draw.line((398, 238, 390, 270), fill="#52616b", width=7)
        draw.line((434, 238, 442, 270), fill="#52616b", width=7)
        method, source_url = "local_pictogram", None
    elif normalized_word == "eighteen":
        draw.ellipse((218, 58, 422, 262), fill="#e8f1fb", outline="#1a5fb4", width=5)
        draw.text(
            (320, 158), "18", anchor="mm", fill="#1a5fb4", font=load_font(118)
        )
        method, source_url = "local_pictogram", None
    else:
        emoji = fetch_emoji(session, code)
    if normalized_word not in custom_pictograms and emoji is not None:
        emoji.thumbnail((190, 190), Image.Resampling.LANCZOS)
        canvas.paste(emoji, ((640 - emoji.width) // 2, 55), emoji)
        method = "twemoji_pictogram"
        source_url = TWEMOJI_URL.format(code=code)
    elif normalized_word not in custom_pictograms:
        draw.rounded_rectangle(
            (230, 65, 410, 245), radius=28, fill="#e8f1fb", outline="#1a5fb4", width=4
        )
        draw.text(
            (320, 155), "•", anchor="mm", fill="#1a5fb4", font=load_font(100)
        )
        method, source_url = "local_pictogram", None

    word_font = load_font(34 if len(word) < 24 else 27)
    y = 310
    for line in wrap_text(draw, word, word_font):
        draw.text((320, y), line, anchor="mm", fill="#1a5fb4", font=word_font)
        y += 38
    translation_font = load_font(19 if len(translation) < 42 else 15)
    for line in wrap_text(draw, translation, translation_font)[:2]:
        draw.text((320, y + 4), line, anchor="mm", fill="#27ae60", font=translation_font)
        y += 25
    draw.text((320, 430), unit, anchor="mm", fill="#6b7280", font=load_font(14))
    canvas.save(output, format="JPEG", quality=88, optimize=True)
    return method, source_url


def save_attributions(records: dict[str, dict[str, object]]) -> None:
    ATTRIBUTION_FILE.parent.mkdir(parents=True, exist_ok=True)
    ATTRIBUTION_FILE.write_text(
        json.dumps(list(records.values()), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def main() -> None:
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    entries = load_words()
    words = unique_words(entries)
    first_entry_by_word = {}
    for entry in entries:
        first_entry_by_word.setdefault(str(entry["word"]).casefold(), entry)

    records: dict[str, dict[str, object]] = {}
    if ATTRIBUTION_FILE.is_file():
        existing = json.loads(ATTRIBUTION_FILE.read_text(encoding="utf-8"))
        records.update({str(item["word"]).casefold(): item for item in existing})

    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})
    # Wikimedia may return HTTP 429 during large batches. Retry GET requests
    # with exponential backoff and honor Retry-After instead of abandoning the
    # rest of the class after the first rate-limit response.
    retry = Retry(
        total=5,
        connect=3,
        read=3,
        status=5,
        backoff_factor=2,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset({"GET"}),
        respect_retry_after_header=True,
    )
    session.mount("https://", HTTPAdapter(max_retries=retry))
    used_urls = {
        str(item["url"])
        for item in records.values()
        if item.get("method") == "wikimedia_commons_photo"
    }
    api_errors: list[str] = []
    api_rate_limited = False
    commons_searches = 0
    fallback_count = 0
    unresolved: list[dict[str, str]] = []

    for index, word in enumerate(words, start=1):
        output = IMAGES_DIR / image_filename(word)
        record = records.get(word.casefold())
        if output.is_file() and record and (not PHOTO_ONLY or record.get("method") == "wikimedia_commons_photo"):
            print(f"[{index}/{len(words)}] Exists: {word}")
            continue
        if PHOTO_ONLY and output.is_file():
            output.unlink()

        entry = first_entry_by_word[word.casefold()]
        unit = str(entry["unit"])
        translation = str(entry["translation"])
        chosen = None
        search_error = ""
        searched_commons = False
        if (
            (PHOTO_ONLY or word.casefold() not in PREFER_PICTOGRAM)
            and not api_rate_limited
            and (
                MAX_COMMONS_SEARCHES is None
                or commons_searches < MAX_COMMONS_SEARCHES
            )
        ):
            commons_searches += 1
            searched_commons = True
            try:
                ranked = sorted(
                    search_wikimedia(session, word),
                    key=lambda result: candidate_score(word, result),
                    reverse=True,
                )
                for candidate in ranked:
                    score = candidate_score(word, candidate)
                    candidate_url = str(candidate.get("url") or "")
                    if score < 3.2 or candidate_url in used_urls:
                        continue
                    try:
                        fetch_photo(session, candidate, output)
                        chosen = candidate
                        used_urls.add(candidate_url)
                        break
                    except (
                        requests.RequestException,
                        OSError,
                        UnidentifiedImageError,
                        ValueError,
                    ) as error:
                        search_error = f"Image download failed: {error}"
            except requests.RequestException as error:
                search_error = f"Wikimedia search failed: {error}"
                api_errors.append(f"{word}: {search_error}")
                if (
                    isinstance(error, requests.HTTPError)
                    and error.response is not None
                    and error.response.status_code == 429
                ):
                    api_rate_limited = True

        if chosen is not None:
            records[word.casefold()] = {
                "word": word,
                "filename": output.name,
                "method": "wikimedia_commons_photo",
                "title": str(chosen.get("title") or ""),
                "creator": str(chosen.get("creator") or ""),
                "url": str(chosen.get("url") or ""),
                "landing_page": str(chosen.get("landing_page") or ""),
                "license": str(chosen.get("license") or ""),
                "license_url": str(chosen.get("license_url") or ""),
                "query": QUERY_OVERRIDES.get(word.casefold(), word),
                "match_score": round(candidate_score(word, chosen), 2),
            }
            print(
                f"[{index}/{len(words)}] Commons photo "
                f"({candidate_score(word, chosen):.1f}): {word}"
            )
        elif PHOTO_ONLY:
            output.unlink(missing_ok=True)
            records.pop(word.casefold(), None)
            unresolved.append({"word": word, "unit": unit, "reason": search_error or "No sufficiently relevant photo found"})
            print(f"[{index}/{len(words)}] NEEDS PHOTO REVIEW: {word}")
        else:
            method, source_url = create_pictogram(
                session, word, translation, unit, output
            )
            records[word.casefold()] = {
                "word": word,
                "filename": output.name,
                "method": method,
                "url": source_url or "",
                "license": "CC BY 4.0" if source_url else "Locally generated",
                "license_url": (
                    "https://creativecommons.org/licenses/by/4.0/"
                    if source_url
                    else ""
                ),
                "unit": unit,
                "search_error": search_error,
            }
            fallback_count += 1
            print(f"[{index}/{len(words)}] Pictogram: {word}")

        if index % 10 == 0:
            save_attributions(records)
        if searched_commons:
            time.sleep(SEARCH_DELAY_SECONDS)

    save_attributions(records)
    if PHOTO_ONLY:
        (IMAGES_DIR.parent / "photo_review_queue.json").write_text(json.dumps(unresolved, ensure_ascii=False, indent=2), encoding="utf-8")
    missing = [word for word in words if not (IMAGES_DIR / image_filename(word)).is_file()]
    if missing and not PHOTO_ONLY:
        raise RuntimeError(f"Images are missing for {len(missing)} words: {missing}")
    print(
        f"Images processed: {len(words)} words, {fallback_count} pictograms, {len(unresolved)} awaiting photos. "
        f"Attribution: {ATTRIBUTION_FILE}"
    )
    for error in api_errors:
        print(f"Wikimedia warning (pictogram fallback used): {error}")


if __name__ == "__main__":
    main()
