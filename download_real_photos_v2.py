#!/usr/bin/env python3
"""
Download REAL photos from Openverse (CC-licensed) and Wikimedia Commons
for concrete nouns in the Spotlight 2 word list.
Replaces emoji images with real photos.
"""

import json
import requests
import time
import os
from pathlib import Path
from PIL import Image
from io import BytesIO

WORDS_FILE = "words.json"
IMAGES_DIR = Path("media/images")
ATTRIBUTION_FILE = "media/image_attribution.json"

OPENVERSE_DELAY = 1.0
WIKIMEDIA_DELAY = 4.0

CONCRETE_NOUNS = [
    "brother", "children", "daddy", "friend", "grandma", "grandpa", "mummy", "sister",
    "mother", "father", "baby", "boy", "girl", "man", "woman", "people", "clown", "magician",
    "bed", "chair", "home", "house", "table", "door", "window", "bathroom", "bedroom",
    "living room", "bath", "garden", "radio", "tree house", "shelf", "toy box",
    "country house", "green house", "bird house",
    "apple", "banana", "biscuit", "burger", "chips", "chocolate", "sandwich", "ice cream",
    "milk", "orange juice", "pizza", "bread", "meat", "pie", "fruit", "vegetable", "dish",
    "animal", "bird", "chimp", "fish", "frog", "horse", "cat", "dog", "rabbit", "bear",
    "lion", "tiger", "elephant", "monkey", "panda", "kangaroo", "hamster", "parrot",
    "turtle", "goldfish", "puppet", "teddy bear", "toy soldier",
    "ballerina", "doll", "ball", "jack-in-the-box", "toy", "puppet", "toy soldier",
    "coat", "hat", "jacket", "shorts", "shoes", "skirt", "socks", "T-shirt", "jeans",
    "clothes", "boots", "gloves", "scarf",
    "beach", "flower", "sea", "sun", "tree", "grass", "sky", "cloud", "rain", "snow",
    "island", "mountain", "river", "lake", "forest", "desert",
    "dance", "jump", "run", "sing", "swim", "fly", "climb", "eat", "drink", "sleep",
    "read", "write", "draw", "paint", "cook", "play", "help", "give", "take", "put on",
    "take off", "wear", "look at", "see", "make",
    "red", "blue", "green", "yellow", "black", "white", "brown", "orange", "pink",
    "purple", "grey", "dark hair", "fair hair",
    "eye", "ear", "nose", "hand", "foot", "head", "mouth", "teeth", "hair",
    "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
    "shop", "school", "park", "zoo", "farm", "circus", "town", "village", "country",
    "UK", "Great Britain", "Russia", "southwest", "Cornwall",
    "autumn", "spring", "summer", "winter", "birthday", "party", "candle", "holiday",
    "boat", "car", "bus", "bike", "train", "plane", "ball", "book", "pen", "pencil",
    "bag", "camera", "phone", "computer", "TV", "clock", "watch", "key", "umbrella",
    "cute", "gnome", "magic", "music", "popular", "different", "all kinds of"
]
SEARCH_TERMS = {
    "living room": "living room interior",
    "tree house": "treehouse",
    "toy box": "toy box storage",
    "toy soldier": "toy soldier figurine",
    "jack-in-the-box": "jack in the box toy",
    "ice cream": "ice cream cone",
    "orange juice": "orange juice glass",
    "dark hair": "dark hair person",
    "fair hair": "blonde hair person",
    "teddy bear": "teddy bear plush toy",
    "bird house": "birdhouse",
    "green house": "greenhouse",
    "country house": "country house exterior",
    "radio": "vintage radio",
    "shelf": "bookshelf",
    "ballerina": "ballerina dancing",
    "chimp": "chimpanzee",
    "magic": "magic wand",
    "music": "musical notes",
    "cute": "cute animal",
    "different": "different objects",
    "all kinds of": "various objects",
    "popular": "popular food",
    "UK": "United Kingdom flag",
    "Great Britain": "Great Britain map",
    "Russia": "Russia flag",
    "southwest": "southwest landscape",
    "Cornwall": "Cornwall coast",
    "dish": "food dish",
    "vegetable": "vegetables",
    "fruit": "fruits",
    "meat": "meat",
    "pie": "pie dessert",
    "bread": "bread loaf",
    "chips": "potato chips",
    "burger": "hamburger",
    "sandwich": "sandwich",
    "pizza": "pizza",
    "chocolate": "chocolate bar",
    "biscuit": "biscuit cookie",
    "apple": "apple fruit",
    "banana": "banana fruit",
    "milk": "glass of milk",
    "candle": "candle",
    "party": "birthday party",
    "birthday": "birthday cake",
    "holiday": "holiday celebration",
    "autumn": "autumn leaves",
    "spring": "spring flowers",
    "summer": "summer beach",
    "winter": "winter snow",
    "sun": "sun",
    "flower": "flower",
    "sea": "sea ocean",
    "beach": "beach",
    "island": "island",
    "garden": "garden",
    "park": "park",
    "zoo": "zoo animals",
    "farm": "farm animals",
    "circus": "circus tent",
    "town": "town",
    "village": "village",
    "shop": "shop store",
    "school": "school building",
    "boat": "boat",
    "car": "car",
    "bus": "bus",
    "bike": "bicycle",
    "train": "train",
    "plane": "airplane",
    "ball": "ball",
    "book": "book",
    "pen": "pen",
    "pencil": "pencil",
    "bag": "bag",
    "camera": "camera",
    "phone": "smartphone",
    "computer": "computer",
    "TV": "television",
    "clock": "clock",
    "watch": "watch",
    "key": "key",
    "umbrella": "umbrella",
    "coat": "coat",
    "hat": "hat",
    "jacket": "jacket",
    "shorts": "shorts",
    "shoes": "shoes",
    "skirt": "skirt",
    "socks": "socks",
    "T-shirt": "t-shirt",
    "jeans": "jeans",
    "clothes": "clothes",
    "boots": "boots",
    "gloves": "gloves",
    "scarf": "scarf",
    "eye": "eye",
    "ear": "ear",
    "nose": "nose",
    "hand": "hand",
    "foot": "foot",
    "head": "head",
    "mouth": "mouth",
    "teeth": "teeth",
    "hair": "hair",
    "cat": "cat",
    "dog": "dog",
    "rabbit": "rabbit",
    "bear": "bear",
    "lion": "lion",
    "tiger": "tiger",
    "elephant": "elephant",
    "monkey": "monkey",
    "panda": "panda",
    "kangaroo": "kangaroo",
    "hamster": "hamster",
    "parrot": "parrot",
    "turtle": "turtle",
    "goldfish": "goldfish",
    "brother": "brother",
    "children": "children playing",
    "daddy": "father",
    "friend": "friends",
    "grandma": "grandmother",
    "grandpa": "grandfather",
    "mummy": "mother",
    "sister": "sister",
    "mother": "mother",
    "father": "father",
    "baby": "baby",
    "boy": "boy",
    "girl": "girl",
    "man": "man",
    "woman": "woman",
    "people": "people",
    "clown": "clown",
    "magician": "magician",
    "puppet": "hand puppet",
    "toy soldier": "toy soldier",
    "ballerina": "ballerina",
    "doll": "doll",
    "bed": "bed",
    "chair": "chair",
    "home": "house",
    "house": "house",
    "table": "table",
    "door": "door",
    "window": "window",
    "bathroom": "bathroom",
    "bedroom": "bedroom",
    "bath": "bathtub",
    "garden": "garden",
    "radio": "radio",
    "shelf": "shelf",
    "dance": "dancing",
    "jump": "jumping",
    "run": "running",
    "sing": "singing",
    "swim": "swimming",
    "fly": "flying",
    "climb": "climbing",
    "eat": "eating",
    "drink": "drinking",
    "sleep": "sleeping",
    "read": "reading",
    "write": "writing",
    "draw": "drawing",
    "paint": "painting",
    "cook": "cooking",
    "play": "playing",
    "help": "helping",
    "give": "giving",
    "take": "taking",
    "put on": "putting on clothes",
    "take off": "taking off clothes",
    "wear": "wearing clothes",
    "look at": "looking at",
    "see": "seeing",
    "make": "making",
    "one": "number 1",
    "two": "number 2",
    "three": "number 3",
    "four": "number 4",
    "five": "number 5",
    "six": "number 6",
    "seven": "number 7",
    "eight": "number 8",
    "nine": "number 9",
    "ten": "number 10"
}

def clean_filename(word):
    clean = word.lower().strip().replace("`", "'").replace("'", "'").split("(")[0].strip()
    clean = clean.replace(" ", "_").replace("?", "").replace("!", "").replace(".", "").replace(",", "").replace("'", "")
    return clean

def search_openverse(query):
    url = "https://api.openverse.org/v1/images/"
    params = {"q": query, "license": "cc0,cc-by,cc-by-sa", "page_size": 5, "format": "json"}
    try:
        r = requests.get(url, params=params, timeout=15)
        if r.status_code == 200:
            data = r.json()
            for result in data.get("results", []):
                u = result.get("url")
                if u and u.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                    return {"url": u, "title": result.get("title", ""), "creator": result.get("creator", ""), "license": result.get("license", ""), "license_url": result.get("license_url", ""), "source": "Openverse", "attribution": result.get("attribution", "")}
    except Exception as e:
        print(f"  Openverse error for '{query}': {e}")
    return None
def search_wikimedia(query):
    url = "https://commons.wikimedia.org/w/api.php"
    params = {"action": "query", "format": "json", "list": "search", "srsearch": query, "srlimit": 5, "srnamespace": 6}
    try:
        r = requests.get(url, params=params, timeout=15)
        if r.status_code == 200:
            data = r.json()
            for sr in data.get("query", {}).get("search", []):
                title = sr.get("title", "")
                if title.startswith("File:"):
                    fi = get_wikimedia_file_info(title[5:])
                    if fi: return fi
    except Exception as e:
        print(f"  Wikimedia error for '{query}': {e}")
    return None

def get_wikimedia_file_info(filename):
    url = "https://commons.wikimedia.org/w/api.php"
    params = {"action": "query", "format": "json", "prop": "imageinfo", "titles": f"File:{filename}", "iiprop": "url|extmetadata", "iiurlwidth": 800}
    try:
        r = requests.get(url, params=params, timeout=15)
        if r.status_code == 200:
            data = r.json()
            for page in data.get("query", {}).get("pages", {}).values():
                if "imageinfo" in page:
                    info = page["imageinfo"][0]
                    u = info.get("url", "")
                    extmeta = info.get("extmetadata", {})
                    lic = extmeta.get("LicenseShortName", {}).get("value", "")
                    if lic in ["CC0", "CC BY", "CC BY-SA", "PD"]:
                        return {"url": u, "title": extmeta.get("ImageDescription", {}).get("value", ""), "creator": extmeta.get("Artist", {}).get("value", ""), "license": lic, "license_url": extmeta.get("LicenseUrl", {}).get("value", ""), "source": "Wikimedia Commons", "attribution": extmeta.get("AttributionRequired", {}).get("value", "")}
    except Exception as e:
        print(f"  Wikimedia file info error for '{filename}': {e}")
    return None

def download_image(url, save_path):
    try:
        r = requests.get(url, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
        if r.status_code == 200:
            img = Image.open(BytesIO(r.content))
            if img.mode in ("RGBA", "P", "LA"):
                img = img.convert("RGB")
            img.save(save_path, "JPEG", quality=85)
            return True
    except Exception as e:
        print(f"  Download failed: {e}")
    return False

def load_attribution():
    if os.path.exists(ATTRIBUTION_FILE):
        with open(ATTRIBUTION_FILE, encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_attribution(attr):
    with open(ATTRIBUTION_FILE, "w", encoding="utf-8") as f:
        json.dump(attr, f, ensure_ascii=False, indent=2)

def main():
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    with open(WORDS_FILE, encoding="utf-8") as f:
        words_data = json.load(f)
    all_words = [entry["word"] for entry in words_data]
    unique_words = list(dict.fromkeys(all_words))
    target_words = []
    for word in unique_words:
        clean = clean_filename(word)
        if clean in SEARCH_TERMS or any(clean == clean_filename(cn) for cn in CONCRETE_NOUNS):
            target_words.append(word)
    print(f"Total unique words: {len(unique_words)}")
    print(f"Target words for real photos: {len(target_words)}")
    attribution = load_attribution()
    downloaded = skipped = failed = 0
    for word in target_words:
        clean = clean_filename(word)
        jpg_path = IMAGES_DIR / f"{clean}.jpg"
        if jpg_path.exists() and jpg_path.stat().st_size > 5000:
            print(f"✓ Already has photo: {word}")
            skipped += 1
            continue
        search_query = SEARCH_TERMS.get(clean, word)
        print(f"\n[{downloaded + skipped + failed + 1}/{len(target_words)}] Searching: '{word}' -> '{search_query}'")
        result = search_openverse(search_query)
        source = "Openverse"
        if not result:
            print(f"  Openverse: no results, trying Wikimedia...")
            time.sleep(WIKIMEDIA_DELAY)
            result = search_wikimedia(search_query)
            source = "Wikimedia Commons"
        if result:
            print(f"  Found on {source}: {result['url'][:80]}...")
            if download_image(result["url"], jpg_path):
                if jpg_path.stat().st_size > 2000:
                    attribution[clean] = {"word": word, "search_term": search_query, "filename": f"{clean}.jpg", "source": source, "url": result["url"], "title": result.get("title", ""), "creator": result.get("creator", ""), "license": result.get("license", ""), "license_url": result.get("license_url", ""), "attribution": result.get("attribution", "")}
                    save_attribution(attribution)
                    print(f"  ✓ Saved: {clean}.jpg ({jpg_path.stat().st_size} bytes)")
                    downloaded += 1
                else:
                    print(f"  ✗ File too small, removing")
                    jpg_path.unlink(missing_ok=True)
                    failed += 1
            else:
                failed += 1
        else:
            print(f"  ✗ No image found")
            failed += 1
        time.sleep(OPENVERSE_DELAY if source == "Openverse" else WIKIMEDIA_DELAY)
    print(f"\n{'='*50}")
    print(f"Summary:")
    print(f"  Downloaded: {downloaded}")
    print(f"  Skipped (already had): {skipped}")
    print(f"  Failed: {failed}")
    print(f"  Total target: {len(target_words)}")
    print(f"{'='*50}")

if __name__ == "__main__":
    main()