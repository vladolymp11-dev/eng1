#!/usr/bin/env python3
import json, requests, time, os
from pathlib import Path
from PIL import Image
from io import BytesIO

IMAGES_DIR = Path("media/images")
ATTRIBUTION_FILE = "media/image_attribution.json"
HEADERS = {"User-Agent": "Spotlight2AnkiDeckBuilder/1.0 (educational non-commercial use)"}

MISSING_WORDS = [
    "table", "tree house", "bird house", "green house", "country house",
    "shelf", "toy box", "jack-in-the-box", "puppet", "toy soldier", "doll",
    "t-shirt", "shorts", "jeans", "skirt", "coat", "hat", "shoes", "socks",
    "jacket", "dress", "shirt", "pants", "boots", "gloves", "scarf",
    "chips", "ice cream", "orange juice", "pizza", "sandwich", "cake", "pie",
    "biscuit", "chocolate", "burger", "soup", "water", "tea", "coffee",
    "bird", "fish", "frog", "horse", "lion", "tiger", "bear", "elephant",
    "monkey", "panda", "kangaroo", "hamster", "parrot", "turtle", "goldfish",
    "beach", "sea", "river", "lake", "forest", "desert", "island", "mountain",
    "cloud", "rain", "snow", "sun", "flower", "tree", "grass", "sky",
    "happy", "sad", "angry", "scared", "tired", "excited", "bored",
    "lovely", "beautiful", "cute", "cool", "warm", "different", "popular",
    "traditional", "wooden",
    "shop", "school", "park", "zoo", "farm", "circus", "town", "village",
    "country", "garden", "camp",
    "dance", "jump", "run", "sing", "swim", "fly", "climb", "eat", "drink",
    "sleep", "read", "write", "draw", "paint", "cook", "play", "help",
    "give", "take", "put on", "take off", "wear", "look at", "see", "make",
    "open", "close", "walk", "stand up",
    "boat", "car", "bus", "bike", "train", "plane",
    "book", "pen", "pencil", "bag", "camera", "phone", "computer", "TV",
    "clock", "watch", "key", "umbrella", "ball", "gift", "balloon",
    "swing", "souvenir", "radio", "candle", "party",
    "eye", "ear", "nose", "hand", "foot", "head", "mouth", "teeth", "hair",
]

SEARCH_QUERIES = {
    "t-shirt": "T-shirt clothing", "shorts": "shorts clothing", "jeans": "jeans denim",
    "skirt": "skirt clothing", "coat": "coat jacket", "hat": "hat cap",
    "shoes": "shoes footwear", "socks": "socks", "jacket": "jacket",
    "dress": "dress", "shirt": "shirt", "pants": "pants trousers",
    "boots": "boots", "gloves": "gloves", "scarf": "scarf",
    "chips": "french fries", "ice cream": "ice cream cone", "orange juice": "orange juice glass",
    "pizza": "pizza slice", "sandwich": "sandwich", "cake": "birthday cake",
    "pie": "pie", "biscuit": "biscuit cookie", "chocolate": "chocolate bar",
    "burger": "hamburger", "soup": "soup bowl", "water": "water glass",
    "tea": "tea cup", "coffee": "coffee cup",
    "bird": "bird", "fish": "fish", "frog": "frog", "horse": "horse",
    "lion": "lion", "tiger": "tiger", "bear": "bear", "elephant": "elephant",
    "monkey": "monkey", "panda": "giant panda", "kangaroo": "kangaroo",
    "hamster": "hamster", "parrot": "parrot", "turtle": "turtle", "goldfish": "goldfish",
    "beach": "beach sand", "sea": "sea ocean", "river": "river", "lake": "lake",
    "forest": "forest", "desert": "desert", "island": "island", "mountain": "mountain",
    "cloud": "cloud", "rain": "rain", "snow": "snow", "sun": "sun",
    "flower": "flower", "tree": "tree", "grass": "grass", "sky": "sky",
    "happy": "smiling face", "sad": "sad face", "angry": "angry face",
    "scared": "scared face", "tired": "tired face", "excited": "excited face",
    "bored": "bored face", "lovely": "beautiful", "beautiful": "beauty",
    "cute": "cute", "cool": "cool", "warm": "warm", "different": "different",
    "popular": "popular", "traditional": "traditional", "wooden": "wood",
    "shop": "shop store", "school": "school building", "park": "park",
    "zoo": "zoo", "farm": "farm", "circus": "circus tent", "town": "town",
    "village": "village", "country": "countryside", "garden": "garden", "camp": "camping",
    "dance": "dancing", "jump": "jumping", "run": "running", "sing": "singing",
    "swim": "swimming", "fly": "flying", "climb": "climbing", "eat": "eating",
    "drink": "drinking", "sleep": "sleeping", "read": "reading", "write": "writing",
    "draw": "drawing", "paint": "painting", "cook": "cooking", "play": "playing",
    "help": "helping", "give": "giving", "take": "taking", "put on": "putting on clothes",
    "take off": "taking off clothes", "wear": "wearing", "look at": "looking",
    "see": "seeing", "make": "making", "open": "opening", "close": "closing",
    "walk": "walking", "stand up": "standing up",
    "boat": "boat", "car": "car", "bus": "bus", "bike": "bicycle",
    "train": "train", "plane": "airplane",
    "book": "book", "pen": "pen", "pencil": "pencil", "bag": "bag",
    "camera": "camera", "phone": "smartphone", "computer": "computer",
    "TV": "television", "clock": "clock", "watch": "watch",
    "key": "key", "umbrella": "umbrella", "ball": "ball",
    "gift": "gift", "balloon": "balloon", "swing": "swing",
    "souvenir": "souvenir", "radio": "radio", "candle": "candle",
    "party": "party",
    "eye": "eye", "ear": "ear", "nose": "nose", "hand": "hand",
    "foot": "foot", "head": "head", "mouth": "mouth", "teeth": "teeth",
    "hair": "hair",
    "table": "table", "tree house": "treehouse", "bird house": "birdhouse",
    "green house": "greenhouse", "country house": "country house",
    "shelf": "bookshelf", "toy box": "toy box", "jack-in-the-box": "jack in the box toy",
    "puppet": "puppet", "toy soldier": "toy soldier", "doll": "doll",
}

def clean_filename(word: str) -> str:
    clean = word.lower().strip().replace("`", "'").replace("'", "'").split("(")[0].strip()
    clean = clean.replace(" ", "_").replace("?", "").replace("!", "").replace(".", "").replace(",", "").replace("'", "")
    return clean

def search_commons(query: str):
    url = "https://commons.wikimedia.org/w/api.php"
    params = {"action": "query", "format": "json", "list": "search", "srsearch": f"{query} photo", "srlimit": 8, "srnamespace": 6}
    try:
        r = requests.get(url, params=params, headers=HEADERS, timeout=10)
        if r.status_code == 200:
            data = r.json()
            for sr in data.get("query", {}).get("search", []):
                title = sr.get("title", "")
                if title.startswith("File:"):
                    fi = get_file_info(title[5:])
                    if fi: return fi
    except Exception as e:
        print(f"  Commons error for '{query}': {e}")
    return None

def get_file_info(filename: str):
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
    attribution = {}
    if os.path.exists(ATTRIBUTION_FILE):
        with open(ATTRIBUTION_FILE, encoding="utf-8", errors="ignore") as f:
            try:
                attribution = json.load(f)
            except:
                attribution = {}
    
    existing_images = set()
    for fname, meta in attribution.items():
        if meta.get("word"):
            existing_images.add(clean_filename(meta["word"]))
    
    words_to_search = []
    for word in MISSING_WORDS:
        clean = clean_filename(word)
        if clean not in existing_images:
            words_to_search.append(word)
    
    print(f"Words already have images: {len(existing_images)}")
    print(f"Words to search for: {len(words_to_search)}")
    
    downloaded = 0
    skipped = 0
    
    for idx, word in enumerate(words_to_search, 1):
        clean = clean_filename(word)
        jpg_path = IMAGES_DIR / f"{clean}.jpg"
        
        if jpg_path.exists():
            print(f"[{idx}/{len(words_to_search)}] '{word}' -> already exists")
            skipped += 1
            continue
            
        print(f"[{idx}/{len(words_to_search)}] '{word}'", end=" ")
        
        search_terms = [
            SEARCH_QUERIES.get(word, word),
            f"{word} photo",
            f"{word} image",
        ]
        
        result = None
        for st in search_terms:
            result = search_commons(st)
            if result:
                break
        
        if result and download_image(result["url"], jpg_path):
            attribution[f"{clean}.jpg"] = {"word": word, "source": "Wikimedia Commons", "url": result["url"], "license": result.get("license", "CC BY-SA")}
            print(f"-> downloaded")
            downloaded += 1
        else:
            print("-> no photo found")
            skipped += 1
        
        time.sleep(0.4)
    
    with open(ATTRIBUTION_FILE, "w", encoding="utf-8") as f:
        json.dump(attribution, f, ensure_ascii=False, indent=2)
    
    print(f"\nDone! Downloaded: {downloaded}, Skipped: {skipped}")

if __name__ == "__main__":
    import json, requests, time, os
    from pathlib import Path
    from PIL import Image
    from io import BytesIO
    
    IMAGES_DIR = Path("media/images")
    ATTRIBUTION_FILE = "media/image_attribution.json"
    HEADERS = {"User-Agent": "Spotlight2AnkiDeckBuilder/1.0 (educational non-commercial use)"}
    
    main()