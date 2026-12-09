import io
import json
import os
import re
import shutil
import time
from pathlib import Path
from urllib.parse import quote

import requests
from PIL import Image, ImageDraw, ImageFont, UnidentifiedImageError

from spotlight3_common import (
    ATTRIBUTION_FILE,
    IMAGES_DIR,
    ROOT,
    image_filename,
    load_words,
    unique_words,
)


WIKIMEDIA_API = "https://commons.wikimedia.org/w/api.php"
PHOTO_ONLY = os.getenv("SPOTLIGHT_PHOTO_ONLY") == "1"
TWEMOJI_URL = (
    "https://raw.githubusercontent.com/twitter/twemoji/master/assets/72x72/{code}.png"
)
CLASS2_IMAGES_DIR = ROOT / "media" / "images"
STOP_WORDS = {
    "a", "an", "and", "at", "back", "be", "for", "from", "himself", "how",
    "in", "it", "let", "me", "of", "on", "or", "out", "the", "their", "to",
    "up", "you",
}

SAFE_PICTOGRAMS = {
    "aeroplane": "1f6eb",
    "again": "1f501",
    "afternoon": "1f306",
    "be late": "23f0",
    "begin": "1f3c1",
    "big": "1f4aa",
    "big brother": "1f466",
    "because": "1f4ac",
    "belong": "1f91d",
    "bloom": "1f338",
    "car": "1f697",
    "by himself": "1f9cd",
    "body": "1f9cd",
    "come": "1f6b6",
    "come on": "1f4aa",
    "chicken": "1f414",
    "computer": "1f4bb",
    "crunch": "1f36a",
    "desk": "1f4da",
    "day": "1f4c5",
    "day off": "1f3d6",
    "drive": "1f697",
    "drink": "1f964",
    "dry": "2600",
    "egg": "1f95a",
    "everyone": "1f465",
    "feet": "1f9b6",
    "fat": "1f9cd",
    "face": "1f642",
    "find out": "1f50d",
    "for short": "1f4ac",
    "full of": "1f4e6",
    "get": "1f4e5",
    "get on the train": "1f682",
    "great": "1f31f",
    "geography": "1f30d",
    "everywhere": "1f30d",
    "how many": "1f522",
    "here you are": "1f91d",
    "history": "1f4dc",
    "in front of": "1f4cd",
    "in the street": "1f6e3",
    "jelly": "1f36e",
    "join": "1f91d",
    "knew": "1f9e0",
    "know": "1f9e0",
    "little": "1f476",
    "little sister": "1f467",
    "let me see": "1f440",
    "love": "2764",
    "long": "1f4cf",
    "leg": "1f9b5",
    "make a sandcastle": "1f3f0",
    "mac": "1f9e5",
    "man": "1f468",
    "men": "1f465",
    "mice": "1f401",
    "mouse": "1f42d",
    "mouth": "1f444",
    "munch": "1f60b",
    "musical box": "1f3b5",
    "need": "2753",
    "next to": "1f4cd",
    "noon": "2600",
    "number": "1f522",
    "object": "1f4e6",
    "nice to see you": "1f44b",
    "of course": "1f44d",
    "once more": "1f501",
    "over there": "1f4cd",
    "past": "23f0",
    "paint a picture": "1f3a8",
    "pasta": "1f35d",
    "phone number": "1f4de",
    "pen": "1f58a",
    "pencil case": "1f4dd",
    "poor": "1f614",
    "present": "1f381",
    "cheese": "1f9c0",
    "cooker": "1f373",
    "quick": "1f3c3",
    "rabbit": "1f430",
    "ring": "1f514",
    "short": "1f4cf",
    "small": "1f41c",
    "spider": "1f577",
    "silly": "1f923",
    "spend": "1f4b5",
    "start": "1f3c1",
    "subject": "1f4da",
    "such as": "1f4d6",
    "school bag": "1f392",
    "sausage": "1f32d",
    "science": "1f52c",
    "school": "1f3eb",
    "art": "1f3a8",
    "maths": "1f522",
    "plus": "2795",
    "ruler": "1f4cf",
    "tall": "1f4cf",
    "teeth": "1f9b7",
    "tooth": "1f9b7",
    "thin": "1f9b4",
    "three-legged": "1f3c3",
    "tie": "1f454",
    "track": "1f686",
    "train": "1f682",
    "upside down": "1f643",
    "welcome back": "1f44b",
    "welcome back!": "1f44b",
    "walk": "1f6b6",
    "duck": "1f986",
    "rainbow": "1f308",
    "think": "1f914",
    "talk": "1f5e3",
    "tortoise": "1f422",
    "whose": "2753",
    "time": "23f0",
    "today": "1f4c5",
    "tomorrow": "1f4c5",
    "friday": "1f4c6",
    "monday": "1f4c6",
    "saturday": "1f4c6",
    "sunday": "1f4c6",
    "thursday": "1f4c6",
    "tuesday": "1f4c6",
    "wednesday": "1f4c6",
    "year": "1f4c6",
    "tv": "1f4fa",
    "add": "2795",
    "age": "1f382",
    "alright": "1f44d",
    "are you ready?": "23f0",
    "bear": "1f43b",
    "bright": "1f4a1",
    "cafe": "2615",
    "canteen": "1f37d",
    "catch": "1f3c0",
    "cheer": "1f64c",
    "clap your hands": "1f44f",
    "change seats": "1fa91",
    "come to mind": "1f9e0",
    "composer": "1f3bc",
    "cousin": "1f46a",
    "drop": "1f4e5",
    "easy": "1f44d",
    "electrical item": "1f50c",
    "end": "1f3c1",
    "everything": "1f30d",
    "fabulous": "1f31f",
    "fairy tale": "1f4d6",
    "famous": "1f31f",
    "farm": "1f69c",
    "fast": "1f3c3",
    "figure out": "1f50d",
    "finish": "1f3c1",
    "flavour": "1f366",
    "fly a kite": "1fa81",
    "follow": "1f463",
    "go home": "1f3e0",
    "go to bed": "1f6cc",
    "get ready": "231b",
    "granddaughter": "1f467",
    "hand": "1f44b",
    "handicraft": "1f9f6",
    "have lunch": "1f96a",
    "hot dog": "1f32d",
    "how do you do?": "1f91d",
    "interesting": "1f929",
    "live": "1f3e0",
    "look out": "1f440",
    "march": "1f4c6",
    "midnight": "1f319",
    "morning": "1f305",
    "naughty": "1f61c",
    "next year": "1f4c6",
    "owner": "1f511",
    "parent": "1f46a",
    "pick a card": "1f0cf",
    "poet": "1f4dd",
    "present it to the class": "1f3a4",
    "put": "1f4e5",
    "put on a play": "1f3ad",
    "quiz": "2753",
    "reading": "1f4d6",
    "relative": "1f46a",
    "relax": "1f60c",
    "ride a bike": "1f6b4",
    "sailor": "1f9e2",
    "sell": "1f4b0",
    "scream": "1f631",
    "set a clock": "23f0",
    "show your photos to the class": "1f4f8",
    "sleep": "1f634",
    "smell": "1f443",
    "smile": "1f642",
    "sportswear": "1f455",
    "stamp your feet": "1f463",
    "stay": "1f6d1",
    "surname": "1f4db",
    "take away": "2796",
    "theatre": "1f3ad",
    "thirty": "1f522",
    "triangle": "1f53a",
    "trick": "1fa84",
    "turkey": "1f983",
    "uncle": "1f468",
    "unusual": "1f47d",
    "well done!": "1f3c6",
    "what`s the matter?": "1f615",
    "what`s wrong?": "1f615",
    "winner": "1f3c6",
    "wish": "1f31f",
    "work in pairs": "1f465",
    "writer": "1f4dd",
    "try again": "1f501",
}

UNIT_PICTOGRAMS = {
    "school again": "1f3eb",
    "school subjects": "1f4da",
    "new member": "1f46a",
    "happy family": "1f46a",
    "jelly": "1f36e",
    "lunch box": "1f371",
    "toys": "1f9f8",
    "in my room": "1f3e0",
    "cows": "1f404",
    "clever animals": "1f43e",
    "grandma": "1f46a",
    "my house": "1f3e0",
    "great time": "1f389",
    "in the park": "1f3d1",
    "fun day": "1f4c5",
    "on sundays": "1f4c6",
    "numbers": "1f522",
    "fun at school": "1f3eb",
    "toy soldier": "1f916",
    "arthur": "1f43b",
    "christmas": "1f384",
    "mother": "1f381",
    "schools in the uk": "1f3eb",
    "bite to eat": "1f37d",
    "tesco": "1f6d2",
    "animals down under": "1f43e",
    "british homes": "1f3e0",
    "get ready": "1f3c3",
    "cartoon": "1f3ac",
    "schools in russia": "1f3eb",
    "families in russia": "1f46a",
    "ice cream": "1f366",
    "durov": "1f3aa",
    "house museums": "1f3db",
    "classroom": "1f4da",
}

QUERY_OVERRIDES = {
    "armchair": "armchair upholstered chair",
    "bell": "hand bell ringing",
    "cooker": "kitchen cooker stove",
    "electrical item": "household electrical appliance",
    "family tree": "family tree diagram",
    "full of": "container full of fruit",
    "get on the train": "person boarding a train",
    "jelly": "fruit jelly dessert",
    "mac": "mackintosh raincoat",
    "musical box": "musical jewelry box",
    "nature study": "children nature study science",
    "object": "classroom object school item",
    "pe": "physical education school sports",
    "present": "wrapped birthday present gift",
    "race": "children running race finish line",
    "ring": "bell ringing",
    "rubber": "school rubber eraser",
    "sack race": "children sack race",
    "sail": "sailing boat",
    "subject": "school subject textbook",
    "tea set": "children toy tea set",
    "three-legged": "three-legged race children",
    "track": "railway track",
}

SEMANTIC_HINTS = {
    "bear": {"animal", "animals", "mammal", "mammals", "ursidae"},
    "camel": {"animal", "animals", "camelidae", "mammal", "mammals"},
    "cow": {"animal", "animals", "cattle", "bovine", "bovidae", "mammal"},
    "crocodile": {"animal", "animals", "reptile", "reptiles", "crocodylia"},
    "duck": {"animal", "animals", "bird", "birds", "waterfowl", "mallard", "ducks"},
    "elephant": {"animal", "animals", "mammal", "mammals", "elephantidae"},
    "hare": {"animal", "animals", "lagomorph", "rabbit", "mammal"},
    "hippo": {"animal", "animals", "hippopotamus", "mammal"},
    "insect": {"animal", "animals", "insect", "insects", "arthropod"},
    "lizard": {"animal", "animals", "reptile", "reptiles", "squamata"},
    "mammal": {"animal", "animals", "mammal", "mammals"},
    "mice": {"animal", "animals", "mouse", "mice", "rodent", "rodents"},
    "mouse": {"animal", "animals", "mouse", "mice", "rodent", "rodents"},
    "parrot": {"animal", "animals", "bird", "birds", "parrots"},
    "pigeon": {"animal", "animals", "bird", "birds", "pigeon", "pigeons"},
    "pony": {"animal", "animals", "horse", "horses", "mammal"},
    "rabbit": {"animal", "animals", "lagomorph", "rabbits", "mammal"},
    "reptile": {"animal", "animals", "reptile", "reptiles"},
    "seahorse": {"animal", "animals", "fish", "fishes", "syngnathidae"},
    "sheep": {"animal", "animals", "mammal", "mammals", "sheep"},
    "spider": {"animal", "animals", "arachnid", "arachnids", "spiders"},
    "snake": {"animal", "animals", "reptile", "reptiles", "serpentes"},
    "tortoise": {"animal", "animals", "reptile", "reptiles", "turtle", "turtles"},
    "whale": {"animal", "animals", "mammal", "mammals", "cetacean", "cetaceans"},
}

VISUAL_AUDIT_PICTOGRAMS = {
    "add",
    "age",
    "alright",
    "are you ready?",
    "bear",
    "belong",
    "by himself",
    "change seats",
    "bright",
    "cafe",
    "canteen",
    "catch",
    "cheer",
    "clap your hands",
    "come to mind",
    "composer",
    "cousin",
    "drop",
    "easy",
    "eighteen",
    "electrical item",
    "eleven",
    "end",
    "everything",
    "fabulous",
    "fairy tale",
    "famous",
    "farm",
    "fast",
    "fifteen",
    "fifty",
    "figure out",
    "finish",
    "flavour",
    "fly a kite",
    "follow",
    "forty",
    "fourteen",
    "go home",
    "go to bed",
    "get ready",
    "granddaughter",
    "hand",
    "handicraft",
    "have lunch",
    "hot dog",
    "how do you do?",
    "interesting",
    "join",
    "live",
    "look out",
    "march",
    "midnight",
    "morning",
    "naughty",
    "next year",
    "nineteen",
    "owner",
    "parent",
    "pick a card",
    "poet",
    "present it to the class",
    "put",
    "put on a play",
    "quiz",
    "rainbow",
    "reading",
    "relative",
    "relax",
    "ride a bike",
    "sailor",
    "scream",
    "sell",
    "set a clock",
    "seventeen",
    "show your photos to the class",
    "silly",
    "sixteen",
    "sleep",
    "smell",
    "smile",
    "sportswear",
    "stamp your feet",
    "stay",
    "surname",
    "take away",
    "theatre",
    "thirteen",
    "thirty",
    "triangle",
    "trick",
    "turkey",
    "twelve",
    "twenty",
    "uncle",
    "unusual",
    "well done!",
    "what`s the matter?",
    "what`s wrong?",
    "winner",
    "wish",
    "work in pairs",
    "writer",
    "try again",
}

PREFER_PICTOGRAM = {
    "aeroplane", "again", "afternoon", "be late", "because", "begin", "big", "come on",
    "art", "behind", "bloom", "body", "car", "chicken", "come", "computer", "crunch", "day",
    "day off", "desk", "drive", "drink", "dry", "duck", "egg",
    "feet", "cheese", "cooker", "fridge",
    "everyone", "everywhere", "face", "fat", "for short",
    "find out", "get", "great", "here you are", "in front of", "in the street",
    "jelly", "knew", "know", "little",
    "let me see",
    "long", "love", "geography", "history", "little sister", "make a sandcastle",
    "mac", "man", "men", "mice", "monday", "mouse", "mouth",
    "nice to see you", "big brother",
    "how many", "need", "next to", "noon", "number", "of course", "once more",
    "full of", "object", "over there", "paint a picture", "past", "phone number",
    "poor", "present", "quick", "rabbit", "ring",
    "plus", "rubber", "ruler", "school", "school bag", "short", "small", "spend", "start",
    "munch", "musical box", "pasta", "pencil case", "sausage", "science",
    "spider", "such as", "tall", "teeth", "tooth", "train", "leg",
    "talk", "thin", "think", "tortoise", "three-legged", "tie", "time",
    "today", "tv", "walk",
    "tomorrow", "upside down",
    "welcome back", "welcome back!", "whose", "pen", "friday", "saturday",
    "sunday", "thursday",
    "tuesday", "wednesday", "year",
}
PREFER_PICTOGRAM.update(VISUAL_AUDIT_PICTOGRAMS)

FORCE_PICTOGRAM = {
    "behind",
    "big",
    "come",
    "day",
    "bloom",
    "car",
    "everywhere",
    "desk",
    "duck",
    "fridge",
    "drive",
    "drink",
    "egg",
    "feet",
    "face",
    "cheese",
    "cooker",
    "aeroplane",
    "body",
    "computer",
    "find out",
    "fat",
    "full of",
    "here you are",
    "munch",
    "sausage",
    "chicken",
    "crunch",
    "jelly",
    "let me see",
    "musical box",
    "big brother",
    "art",
    "geography",
    "history",
    "how many",
    "love",
    "little sister",
    "leg",
    "long",
    "make a sandcastle",
    "in front of",
    "man",
    "mouse",
    "mouth",
    "next to",
    "nice to see you",
    "object",
    "paint a picture",
    "pen",
    "pasta",
    "pencil case",
    "phone number",
    "spider",
    "rabbit",
    "plus",
    "ruler",
    "school bag",
    "school",
    "science",
    "teeth",
    "tooth",
    "train",
    "think",
    "talk",
    "tortoise",
    "thin",
    "tall",
    "short",
    "small",
    "welcome back",
    "welcome back!",
    "walk",
    "time",
    "year",
    "tv",
}
FORCE_PICTOGRAM.update(VISUAL_AUDIT_PICTOGRAMS)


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
    def has_token(token: str, candidates: set[str]) -> bool:
        variants = {token, f"{token}s", f"{token}es"}
        if token.endswith("y") and len(token) > 2:
            variants.add(f"{token[:-1]}ies")
        return bool(variants & candidates)

    matched_title = {
        token for token in word_tokens if has_token(token, title_tokens)
    }
    matched_tags = {
        token for token in word_tokens if has_token(token, tag_tokens)
    }
    coverage = len(matched_title) / len(word_tokens)
    score = 2.2 * coverage + 0.35 * len(matched_title) + 0.12 * len(matched_tags)
    hint_matches = SEMANTIC_HINTS.get(word.casefold(), set()) & tag_tokens
    score += 0.8 * len(hint_matches)
    if word.casefold() in SEMANTIC_HINTS and not hint_matches:
        score -= 2.5

    normalized_title = " ".join(title.casefold().split())
    normalized_word = " ".join(word.casefold().split())
    if normalized_word and normalized_word in normalized_title:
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
    query = QUERY_OVERRIDES.get(word.casefold(), word)
    last_error: Exception | None = None
    for attempt in range(5):
        try:
            response = session.get(
                WIKIMEDIA_API,
                params={
                    "action": "query",
                    "format": "json",
                    "generator": "search",
                    "gsrsearch": f"filetype:bitmap {query}",
                    "gsrnamespace": 6,
                    "gsrlimit": 30,
                    "prop": "imageinfo|categories",
                    "iiprop": "url|extmetadata|size",
                    "iiurlwidth": 720,
                    "cllimit": 20,
                },
                timeout=25,
            )
            response.raise_for_status()
            pages = response.json().get("query", {}).get("pages", {}).values()
            results: list[dict[str, object]] = []
            for page in pages:
                image_info = (page.get("imageinfo") or [{}])[0]
                metadata = image_info.get("extmetadata") or {}
                license_name = plain_text(
                    (metadata.get("LicenseShortName") or {}).get("value")
                )
                width = int(image_info.get("width") or 0)
                height = int(image_info.get("height") or 0)
                if not allowed_commons_license(license_name):
                    continue
                if width < 160 or height < 120:
                    continue

                title = str(page.get("title") or "").removeprefix("File:")
                description = plain_text(
                    (metadata.get("ImageDescription") or {}).get("value")
                )
                categories = [
                    str(category.get("title") or "").removeprefix("Category:")
                    for category in page.get("categories", [])
                ]
                artist = plain_text((metadata.get("Artist") or {}).get("value"))
                file_page = (
                    "https://commons.wikimedia.org/wiki/"
                    + quote(str(page.get("title") or "").replace(" ", "_"), safe=":")
                )
                results.append(
                    {
                        "title": title,
                        "creator": artist[:300],
                        "description": description[:1000],
                        "tags": categories,
                        "url": image_info.get("url", ""),
                        "download_url": image_info.get("thumburl")
                        or image_info.get("url", ""),
                        "landing_page": file_page,
                        "license": license_name,
                        "license_url": plain_text(
                            (metadata.get("LicenseUrl") or {}).get("value")
                        ),
                        "width": width,
                        "height": height,
                    }
                )
            return results
        except requests.RequestException as error:
            last_error = error
            if attempt == 4:
                break
            retry_after = response.headers.get("Retry-After") if "response" in locals() else None
            try:
                delay = float(retry_after) if retry_after else 2 ** attempt
            except ValueError:
                delay = 2 ** attempt
            time.sleep(min(delay, 30))
    raise RuntimeError(f"Wikimedia Commons search failed for {word!r}: {last_error}")


def fetch_photo(
    session: requests.Session, result: dict[str, object], output: Path
) -> None:
    url = str(result.get("download_url") or result.get("url") or "")
    if not url.startswith("https://"):
        raise ValueError(f"Openverse returned an unsafe or missing image URL: {url!r}")
    response = session.get(url, timeout=30)
    response.raise_for_status()
    with Image.open(io.BytesIO(response.content)) as source:
        image = source.convert("RGB")
        image.thumbnail((720, 720), Image.Resampling.LANCZOS)
        image.save(output, format="JPEG", quality=84, optimize=True)


def fetch_emoji(
    session: requests.Session, code: str
) -> Image.Image | None:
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
        Path(r"C:\Windows\Fonts\arial.ttf"),
        Path(r"C:\Windows\Fonts\segoeui.ttf"),
    ):
        if font_path.is_file():
            return ImageFont.truetype(str(font_path), size=size)
    return ImageFont.load_default()


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont) -> list[str]:
    lines: list[str] = []
    current = ""
    for part in text.split():
        candidate = f"{current} {part}".strip()
        if current and draw.textbbox((0, 0), candidate, font=font)[2] > 540:
            lines.append(current)
            current = part
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines[:3]


def draw_local_concept(draw: ImageDraw.ImageDraw, word: str) -> bool:
    blue = "#4a90d9"
    orange = "#f4a340"
    green = "#59b57a"
    outline = "#245b8f"
    number_words = {
        "eleven": "11",
        "twelve": "12",
        "thirteen": "13",
        "fourteen": "14",
        "fifteen": "15",
        "sixteen": "16",
        "seventeen": "17",
        "eighteen": "18",
        "nineteen": "19",
        "twenty": "20",
        "thirty": "30",
        "forty": "40",
        "fifty": "50",
    }

    if word in number_words:
        draw.rounded_rectangle(
            (190, 65, 450, 255), radius=36, fill="#e8f1fb", outline=outline, width=5
        )
        draw.text(
            (320, 160),
            number_words[word],
            anchor="mm",
            fill=blue,
            font=load_font(130),
        )
    elif word in {"big", "small"}:
        large_color, small_color = (
            (blue, "#cbd5e1") if word == "big" else ("#cbd5e1", blue)
        )
        draw.ellipse((205, 65, 385, 245), fill=large_color, outline=outline, width=5)
        draw.ellipse((415, 175, 485, 245), fill=small_color, outline=outline, width=4)
    elif word in {"fat", "thin"}:
        wide_color, narrow_color = (
            (blue, "#cbd5e1") if word == "fat" else ("#cbd5e1", blue)
        )
        draw.rounded_rectangle(
            (205, 105, 345, 225), radius=55, fill=wide_color, outline=outline, width=5
        )
        draw.rounded_rectangle(
            (390, 105, 450, 225), radius=28, fill=narrow_color, outline=outline, width=5
        )
    elif word in {"tall", "short"}:
        short_color, tall_color = (
            ("#cbd5e1", blue) if word == "tall" else (blue, "#cbd5e1")
        )
        draw.rounded_rectangle(
            (220, 145, 290, 245), radius=12, fill=short_color, outline=outline, width=4
        )
        draw.rounded_rectangle(
            (380, 65, 450, 245), radius=12, fill=tall_color, outline=outline, width=4
        )
    elif word == "long":
        draw.rounded_rectangle(
            (165, 100, 485, 165), radius=30, fill=blue, outline=outline, width=4
        )
        draw.rounded_rectangle(
            (245, 195, 365, 240), radius=20, fill="#cbd5e1", outline=outline, width=4
        )
    elif word in {"behind", "in front of"}:
        if word == "behind":
            draw.rounded_rectangle((220, 75, 390, 230), radius=18, fill=blue, outline=outline, width=4)
            draw.ellipse((330, 125, 490, 255), fill=orange, outline=outline, width=4)
        else:
            draw.ellipse((220, 125, 380, 255), fill=orange, outline=outline, width=4)
            draw.rounded_rectangle((325, 75, 495, 230), radius=18, fill=blue, outline=outline, width=4)
    elif word == "next to":
        draw.rounded_rectangle((190, 95, 320, 225), radius=18, fill=blue, outline=outline, width=4)
        draw.rounded_rectangle((340, 95, 470, 225), radius=18, fill=orange, outline=outline, width=4)
    elif word == "full of":
        draw.rounded_rectangle((225, 95, 430, 250), radius=18, fill="white", outline=outline, width=7)
        for x, y, color in (
            (270, 145, blue), (325, 135, orange), (380, 150, green),
            (290, 200, green), (350, 205, blue), (395, 205, orange),
        ):
            draw.ellipse((x - 18, y - 18, x + 18, y + 18), fill=color)
    elif word == "cooker":
        draw.rounded_rectangle(
            (205, 95, 435, 260), radius=16, fill="#e5e7eb", outline=outline, width=7
        )
        for x in (245, 300, 355, 410):
            draw.ellipse((x - 14, 108, x + 14, 136), fill="white", outline=outline, width=3)
        draw.rounded_rectangle(
            (230, 160, 410, 242), radius=8, fill="white", outline=outline, width=5
        )
        draw.rectangle((255, 180, 385, 225), fill="#cbd5e1", outline=outline, width=3)
    elif word == "pencil case":
        draw.rounded_rectangle(
            (185, 115, 455, 225), radius=28, fill=orange, outline=outline, width=6
        )
        draw.line((205, 140, 435, 140), fill="#9a5c1f", width=4)
        draw.polygon(((245, 190), (315, 155), (330, 170), (260, 205)), fill=blue)
        draw.polygon(((315, 155), (337, 145), (330, 170)), fill="#f3d37a")
        draw.polygon(((235, 195), (245, 190), (260, 205), (247, 210)), fill="#d86b5f")
    elif word == "fridge":
        draw.rounded_rectangle(
            (245, 55, 405, 275), radius=16, fill="white", outline=outline, width=7
        )
        draw.line((250, 130, 400, 130), fill=outline, width=5)
        draw.rounded_rectangle((375, 78, 388, 112), radius=6, fill=blue)
        draw.rounded_rectangle((375, 151, 388, 212), radius=6, fill=blue)
    elif word == "change seats":
        for x in (165, 400):
            draw.rounded_rectangle(
                (x, 75, x + 72, 165), radius=14, fill="#e8f1fb", outline=outline, width=6
            )
            draw.line((x, 165, x + 95, 165), fill=outline, width=6)
            draw.line((x + 12, 165, x + 12, 250), fill=outline, width=6)
            draw.line((x + 83, 165, x + 83, 250), fill=outline, width=6)
        draw.line((270, 125, 365, 125), fill=orange, width=7)
        draw.polygon(((365, 125), (343, 112), (343, 138)), fill=orange)
        draw.line((365, 215, 270, 215), fill=green, width=7)
        draw.polygon(((270, 215), (292, 202), (292, 228)), fill=green)
    elif word == "make a sandcastle":
        sand = "#d9b477"
        draw.ellipse((140, 220, 500, 280), fill="#f3dfb2")
        draw.rectangle((220, 140, 420, 250), fill=sand, outline="#9a7138", width=4)
        draw.rectangle((175, 105, 250, 250), fill=sand, outline="#9a7138", width=4)
        draw.rectangle((390, 105, 465, 250), fill=sand, outline="#9a7138", width=4)
        for x in (185, 210, 230, 400, 425, 450):
            draw.rectangle((x, 95, x + 12, 115), fill=sand, outline="#9a7138", width=2)
        draw.polygon(((200, 105), (200, 65), (230, 80)), fill="#e76f51")
        draw.line((200, 65, 200, 110), fill="#74512c", width=3)
        draw.polygon(((425, 105), (425, 65), (455, 80)), fill="#4a90d9")
        draw.line((425, 65, 425, 110), fill="#74512c", width=3)
        draw.arc((290, 190, 350, 260), start=180, end=360, fill="#74512c", width=4)
    else:
        return False
    return True


def create_pictogram(
    session: requests.Session, word: str, unit: str, output: Path
) -> tuple[str, str | None]:
    normalized = word.casefold()
    canvas = Image.new("RGB", (640, 480), "#f6f9fc")
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle(
        (24, 24, 616, 456), radius=28, fill="white", outline="#d8e2ee", width=3
    )
    local_concept = draw_local_concept(draw, normalized)
    code = SAFE_PICTOGRAMS.get(normalized)
    if code is None:
        unit_normalized = unit.casefold()
        code = next(
            (
                icon
                for unit_hint, icon in UNIT_PICTOGRAMS.items()
                if unit_hint in unit_normalized
            ),
            "1f50d",
        )

    emoji = None if local_concept else fetch_emoji(session, code)
    emoji_failed = local_concept or emoji is None
    if not local_concept:
        if emoji is not None:
            emoji.thumbnail((190, 190), Image.Resampling.LANCZOS)
            canvas.paste(emoji, ((640 - emoji.width) // 2, 55), emoji)
        else:
            draw.ellipse((230, 60, 410, 240), fill="#e8f1fb", outline="#1a5fb4", width=5)
            draw.text((320, 150), "?", anchor="mm", fill="#1a5fb4", font=load_font(100))

    font = load_font(38 if len(word) < 23 else 30)
    lines = wrap_text(draw, word, font)
    line_height = 48
    y = 320 - (len(lines) - 1) * line_height // 2
    for line in lines:
        draw.text((320, y), line, anchor="mm", fill="#1a5fb4", font=font)
        y += line_height
    draw.text((320, 420), unit, anchor="mm", fill="#6b7280", font=load_font(16))
    canvas.save(output, format="JPEG", quality=88, optimize=True)

    if emoji_failed:
        return "local_pictogram", None
    emoji_url = TWEMOJI_URL.format(code=code)
    return "twemoji_pictogram", emoji_url


def save_attributions(records: dict[str, dict[str, object]]) -> None:
    ATTRIBUTION_FILE.parent.mkdir(parents=True, exist_ok=True)
    ATTRIBUTION_FILE.write_text(
        json.dumps(list(records.values()), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def main() -> None:
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    entries = load_words()
    unique = unique_words(entries)
    unit_by_word = {
        str(entry["word"]).casefold(): str(entry["unit"]) for entry in entries
    }

    records: dict[str, dict[str, object]] = {}
    if ATTRIBUTION_FILE.is_file():
        existing = json.loads(ATTRIBUTION_FILE.read_text(encoding="utf-8"))
        records.update({str(item["word"]).casefold(): item for item in existing})

    session = requests.Session()
    session.headers.update(
        {"User-Agent": "Spotlight3AnkiVocabulary/1.0 (educational use)"}
    )
    used_urls = {
        str(item["url"])
        for item in records.values()
        if item.get("method")
        in {"openverse_photo", "wikimedia_commons_photo"}
    }
    class2_attribution_path = ROOT / "media" / "image_attribution.json"
    class2_attribution = (
        json.loads(class2_attribution_path.read_text(encoding="utf-8"))
        if class2_attribution_path.is_file()
        else {}
    )
    api_errors: list[str] = []
    fallback_count = 0
    unresolved: list[dict[str, str]] = []

    for index, word in enumerate(unique, start=1):
        output = IMAGES_DIR / image_filename(word)
        record = records.get(word.casefold())
        class2_path = CLASS2_IMAGES_DIR / f"{word.casefold()}.jpg"
        if (
            word.casefold() in {"today", "music", "help"}
            and not PHOTO_ONLY
            and class2_path.is_file()
            and (
                not PHOTO_ONLY
                or class2_attribution.get(class2_path.name, {}).get("source") == "Wikipedia REST API"
            )
        ):
            shutil.copyfile(class2_path, output)
            original = class2_attribution.get(class2_path.name, {})
            records[word.casefold()] = {
                **original,
                "word": word,
                "filename": output.name,
                "method": "reused_class2_image",
                "source_file": class2_path.name,
            }
            save_attributions(records)
            print(f"[{index}/{len(unique)}] Reused verified class-2 image: {word}")
            continue
        if (
            output.is_file()
            and record
            and (not PHOTO_ONLY or record.get("method") in {"wikimedia_commons_photo", "openverse_photo"})
            and not record.get("search_error")
            and word.casefold() not in FORCE_PICTOGRAM
        ):
            print(f"[{index}/{len(unique)}] Exists: {word}")
            continue

        unit = unit_by_word[word.casefold()]
        chosen: dict[str, object] | None = None
        chosen_score = 0.0
        search_error: str | None = None
        if PHOTO_ONLY or word.casefold() not in PREFER_PICTOGRAM:
            try:
                candidates = search_wikimedia(session, word)
                ranked = sorted(
                    candidates,
                    key=lambda item: candidate_score(word, item),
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
                        chosen_score = score
                        used_urls.add(candidate_url)
                        break
                    except (requests.RequestException, OSError, UnidentifiedImageError) as error:
                        search_error = f"Image download failed: {error}"
            except RuntimeError as error:
                search_error = str(error)
                api_errors.append(search_error)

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
                "match_score": round(chosen_score, 2),
            }
            print(f"[{index}/{len(unique)}] Commons photo ({chosen_score:.1f}): {word}")
        elif PHOTO_ONLY:
            output.unlink(missing_ok=True)
            records.pop(word.casefold(), None)
            unresolved.append({"word": word, "unit": unit, "reason": search_error or "No sufficiently relevant photo found"})
            print(f"[{index}/{len(unique)}] NEEDS PHOTO REVIEW: {word}")
        else:
            method, emoji_url = create_pictogram(session, word, unit, output)
            records[word.casefold()] = {
                "word": word,
                "filename": output.name,
                "method": method,
                "url": emoji_url or "",
                "license": "CC BY 4.0" if emoji_url else "Locally generated",
                "license_url": (
                    "https://creativecommons.org/licenses/by/4.0/"
                    if emoji_url
                    else ""
                ),
                "unit": unit,
                "search_error": search_error or "",
            }
            fallback_count += 1
            print(f"[{index}/{len(unique)}] Pictogram: {word}")

        if index % 10 == 0:
            save_attributions(records)
        time.sleep(0.75)

    save_attributions(records)
    if PHOTO_ONLY:
        (IMAGES_DIR.parent / "photo_review_queue.json").write_text(json.dumps(unresolved, ensure_ascii=False, indent=2), encoding="utf-8")
    missing = [
        word for word in unique if not (IMAGES_DIR / image_filename(word)).is_file()
    ]
    if missing and not PHOTO_ONLY:
        raise RuntimeError(f"Images are missing for {len(missing)} words: {missing}")

    print(
        f"Images complete: {len(unique)} files, {fallback_count} pictograms, "
        f"{len(api_errors)} Wikimedia API errors. Attribution: {ATTRIBUTION_FILE}"
    )
    if api_errors:
        for error in api_errors:
            print(f"Wikimedia warning: {error}")


if __name__ == "__main__":
    main()
