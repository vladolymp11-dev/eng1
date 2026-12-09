#!/usr/bin/env python3
import json, requests, time, os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO

WORDS_FILE = "words.json"
IMAGES_DIR = Path("media/images")
ATTRIBUTION_FILE = "media/image_attribution.json"
PHOTO_ONLY = os.getenv("SPOTLIGHT_PHOTO_ONLY") == "1"
HEADERS = {"User-Agent": "Spotlight2AnkiDeckBuilder/1.0 (https://github.com/example/spotlight2-anki; educational non-commercial use)"}

WIKI_QUERY_MAP = {
    "one": "1 (number)", "two": "2 (number)", "three": "3 (number)", "four": "4 (number)",
    "five": "5 (number)", "six": "6 (number)", "seven": "7 (number)", "eight": "8 (number)",
    "nine": "9 (number)", "ten": "10 (number)",
    "cat": "Cat", "dog": "Dog", "apple": "Apple", "banana": "Banana",
    "bread": "Bread", "milk": "Milk", "cheese": "Cheese", "egg": "Egg",
    "bed": "Bed", "chair": "Chair", "table": "Table", "house": "House",
    "home": "House", "book": "Book", "pen": "Pen", "pencil": "Pencil",
    "ball": "Ball", "car": "Car", "bus": "Bus", "train": "Train",
    "plane": "Airplane", "boat": "Boat", "brother": "Family",
    "sister": "Family", "mother": "Mother", "father": "Father",
    "baby": "Infant", "boy": "Boy", "girl": "Girl", "man": "Man",
    "woman": "Woman", "bird": "Bird", "fish": "Fish", "frog": "Frog",
    "horse": "Horse", "rabbit": "Rabbit", "bear": "Bear", "lion": "Lion",
    "tiger": "Tiger", "elephant": "Elephant", "monkey": "Monkey",
    "tree": "Tree", "flower": "Flower", "sun": "Sun", "sea": "Sea",
    "beach": "Beach", "rain": "Rain", "snow": "Snow",
    "coat": "Coat", "hat": "Hat", "jacket": "Jacket", "shorts": "Shorts",
    "shoes": "Shoe", "skirt": "Skirt", "socks": "Sock",
    "t-shirt": "T-shirt", "jeans": "Jeans",
    "eye": "Human eye", "ear": "Ear", "nose": "Nose", "hair": "Hair",
    "shop": "Retail", "school": "School", "park": "Park", "zoo": "Zoo",
    "farm": "Farm", "circus": "Circus", "town": "Town", "village": "Village",
    "country": "Country", "russia": "Russia", "uk": "United Kingdom",
    "great britain": "Great Britain", "cornwall": "Cornwall",
    "birthday": "Birthday", "party": "Party", "candle": "Candle",
    "ice cream": "Ice cream", "orange juice": "Orange juice", "pizza": "Pizza",
    "burger": "Hamburger", "chocolate": "Chocolate", "biscuit": "Biscuit",
    "sandwich": "Sandwich", "chips": "French fries",
    "doll": "Doll", "teddy bear": "Teddy bear", "clown": "Clown",
    "magician": "Magician", "ballerina": "Ballerina", "radio": "Radio",
    "clock": "Clock", "watch": "Watch", "phone": "Smartphone",
    "computer": "Computer", "tv": "Television", "camera": "Camera",
    "key": "Key (lock)", "umbrella": "Umbrella", "bag": "Bag",
    "door": "Door", "window": "Window", "garden": "Garden",
    "bathroom": "Bathroom", "bedroom": "Bedroom", "living room": "Living room",
    "bath": "Bathtub", "tree house": "Treehouse", "bird house": "Nesting box",
    "green house": "Greenhouse", "country house": "Country house",
    "jack-in-the-box": "Jack-in-the-box", "puppet": "Puppet",
    "toy soldier": "Toy soldier", "toy box": "Toy box",
}

def clean_filename(word: str) -> str:
    clean = word.lower().strip().replace("`", "'").replace("'", "'").split("(")[0].strip()
    clean = clean.replace(" ", "_").replace("?", "").replace("!", "").replace(".", "").replace(",", "").replace("'", "")
    return clean

def generate_number_card(num_str: str):
    img = Image.new("RGB", (400, 400), color="#1a5fb4")
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("arial.ttf", 200)
    except:
        font = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), num_str, font=font)
    w = bbox[2] - bbox[0]; h = bbox[3] - bbox[1]
    draw.text(((400 - w) / 2, (400 - h) / 2 - 20), num_str, fill="white", font=font)
    buf = BytesIO()
    img.save(buf, format="JPEG", quality=90)
    return buf.getvalue()

def get_wiki_thumbnail(query: str):
    wiki_title = WIKI_QUERY_MAP.get(query, query.capitalize())
    url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{requests.utils.quote(wiki_title)}"
    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
        if r.status_code == 200:
            data = r.json()
            thumb = data.get("thumbnail")
            if thumb and thumb.get("source"):
                return {"url": thumb["source"], "title": data.get("title", ""), "source": "Wikipedia REST API", "license": "CC BY-SA", "license_url": "https://creativecommons.org/licenses/by-sa/4.0/"}
    except Exception as e:
        print(f"  Wiki summary error for '{query}': {e}")
    return None

def search_wikimedia_commons(query: str):
    wiki_query = WIKI_QUERY_MAP.get(query, query)
    url = "https://commons.wikimedia.org/w/api.php"
    params = {
        "action": "query",
        "format": "json",
        "list": "search",
        "srsearch": f'filetype:bitmap "{wiki_query}" photo',
        "srlimit": 10,
        "srnamespace": 6,
    }
    stop_words = {"a", "an", "the", "to", "of", "in", "on", "and", "for"}
    tokens = [part for part in query.casefold().replace("-", " ").split() if part not in stop_words]
    try:
        r = requests.get(url, params=params, headers=HEADERS, timeout=20)
        r.raise_for_status()
        candidates = r.json().get("query", {}).get("search", [])
        ranked = []
        for result in candidates:
            title = result.get("title", "")
            snippet = result.get("snippet", "")
            searchable = (title + " " + snippet).casefold().replace("_", " ").replace("-", " ")
            matches = sum(1 for token in tokens if token in searchable)
            coverage = matches / max(1, len(tokens))
            exact_phrase = " ".join(tokens) in searchable if tokens else False
            score = coverage + (0.5 if exact_phrase else 0)
            if score >= 0.75 and title.startswith("File:"):
                ranked.append((score, title))
        for _, title in sorted(ranked, reverse=True):
            info = get_wikimedia_file_info(title[5:])
            if info:
                return info
    except Exception as e:
        print(f"  Commons search error for '{query}': {e}")
    return None

def get_wikimedia_file_info(filename: str):
    url = "https://commons.wikimedia.org/w/api.php"
    params = {"action": "query", "format": "json", "prop": "imageinfo", "titles": f"File:{filename}", "iiprop": "url|extmetadata", "iiurlwidth": 800}
    try:
        r = requests.get(url, params=params, headers=HEADERS, timeout=10)
        if r.status_code == 200:
            data = r.json()
            for page in data.get("query", {}).get("pages", {}).values():
                if "imageinfo" in page:
                    info = page["imageinfo"][0]
                    u = info.get("url", "")
                    extmeta = info.get("extmetadata", {})
                    lic = extmeta.get("LicenseShortName", {}).get("value", "")
                    if lic in ["CC0", "CC BY", "CC BY-SA", "PD"]:
                        return {"url": u, "title": extmeta.get("ImageDescription", {}).get("value", ""), "creator": extmeta.get("Artist", {}).get("value", ""), "license": lic, "license_url": extmeta.get("LicenseUrl", {}).get("value", ""), "source": "Wikimedia Commons"}
    except Exception as e:
        print(f"  File info error: {e}")
    return None

def download_image(url: str, save_path: Path):
    try:
        r = requests.get(url, timeout=15, headers=HEADERS)
        if r.status_code == 200:
            img = Image.open(BytesIO(r.content))
            if img.mode in ("RGBA", "P", "LA"):
                img = img.convert("RGB")
            img.save(save_path, "JPEG", quality=88)
            return True
    except Exception as e:
        print(f"  Download error: {e}")
    return False

def main():
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    with open(WORDS_FILE, encoding="utf-8") as f:
        words_data = json.load(f)
    unique_words = list(dict.fromkeys([entry["word"] for entry in words_data]))
    attribution = {}
    if os.path.exists(ATTRIBUTION_FILE):
        with open(ATTRIBUTION_FILE, encoding="utf-8", errors="ignore") as f:
            try:
                attribution = json.load(f)
            except:
                attribution = {}
    downloaded = 0
    unresolved = []
    numbers = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]
    for idx, word in enumerate(unique_words, 1):
        clean = clean_filename(word)
        jpg_path = IMAGES_DIR / f"{clean}.jpg"
        print(f"[{idx}/{len(unique_words)}] '{word}'", end=" ")
        if clean in numbers and not PHOTO_ONLY:
            num_map = {"one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10"}
            content = generate_number_card(num_map.get(clean, clean))
            with open(jpg_path, "wb") as f:
                f.write(content)
            attribution[f"{clean}.jpg"] = {"word": word, "source": "generated_number_card", "license": "Public Domain"}
            print("-> generated number card")
            downloaded += 1
            continue
        colors = {"red": "#FF0000", "blue": "#0000FF", "green": "#00AA00", "yellow": "#FFFF00", "black": "#000000", "white": "#FFFFFF", "brown": "#8B4513", "orange": "#FFA500", "pink": "#FF69B4", "purple": "#800080", "grey": "#808080"}
        if clean in colors and not PHOTO_ONLY:
            img = Image.new("RGB", (400, 400), colors[clean])
            draw = ImageDraw.Draw(img)
            draw.text((200, 200), clean.capitalize(), fill="white" if clean != "white" else "black", anchor="mm")
            buf = BytesIO()
            img.save(buf, format="JPEG", quality=90)
            with open(jpg_path, "wb") as f:
                f.write(buf.getvalue())
            attribution[f"{clean}.jpg"] = {"word": word, "source": "color_square", "license": "Public Domain"}
            print("-> color square")
            downloaded += 1
            continue
        result = None if PHOTO_ONLY else get_wiki_thumbnail(clean)
        source = "Wikimedia Commons" if PHOTO_ONLY else "Wikipedia REST API"
        if not result:
            result = search_wikimedia_commons(clean)
            source = "Wikimedia Commons"
        if result and download_image(result["url"], jpg_path):
            attribution[f"{clean}.jpg"] = {"word": word, "source": source, "url": result["url"], "license": result.get("license", "CC BY-SA")}
            print(f"-> {source} photo downloaded")
            downloaded += 1
        else:
            if PHOTO_ONLY:
                unresolved.append({"word": word, "reason": "No suitable Commons photograph found"})
                attribution.pop(f"{clean}.jpg", None)
                jpg_path.unlink(missing_ok=True)
            print("-> no photo found (skipped)")
        time.sleep(0.5)
    if PHOTO_ONLY:
        (IMAGES_DIR.parent / "photo_review_queue.json").write_text(json.dumps(unresolved, ensure_ascii=False, indent=2), encoding="utf-8")
    with open(ATTRIBUTION_FILE, "w", encoding="utf-8") as f:
        json.dump(attribution, f, ensure_ascii=False, indent=2)
    print(f"\nDone! Processed {downloaded} images.")

if __name__ == "__main__":
    main()