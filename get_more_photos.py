#!/usr/bin/env python3
import json, requests, time, os
from pathlib import Path
from PIL import Image
from io import BytesIO

IMAGES_DIR = Path("media/images")
ATTRIBUTION_FILE = "media/image_attribution.json"
HEADERS = {"User-Agent": "Spotlight2AnkiDeckBuilder/1.0 (educational non-commercial use)"}

MISSING_VISUAL_WORDS = {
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
}

WIKI_QUERY_MAP = {
    "t-shirt": "T-shirt", "shorts": "Shorts", "jeans": "Jeans", "skirt": "Skirt",
    "coat": "Coat", "hat": "Hat", "shoes": "Shoe", "socks": "Sock",
    "jacket": "Jacket", "dress": "Dress", "shirt": "Shirt", "pants": "Trousers",
    "boots": "Boots", "gloves": "Gloves", "scarf": "Scarf",
    "chips": "French fries", "ice cream": "Ice cream", "orange juice": "Orange juice",
    "pizza": "Pizza", "sandwich": "Sandwich", "cake": "Cake", "pie": "Pie",
    "biscuit": "Biscuit", "chocolate": "Chocolate", "burger": "Hamburger",
    "soup": "Soup", "water": "Water", "tea": "Tea", "coffee": "Coffee",
    "bird": "Bird", "fish": "Fish", "frog": "Frog", "horse": "Horse",
    "lion": "Lion", "tiger": "Tiger", "bear": "Bear", "elephant": "Elephant",
    "monkey": "Monkey", "panda": "Giant panda", "kangaroo": "Kangaroo",
    "hamster": "Hamster", "parrot": "Parrot", "turtle": "Turtle", "goldfish": "Goldfish",
    "beach": "Beach", "sea": "Sea", "river": "River", "lake": "Lake",
    "forest": "Forest", "desert": "Desert", "island": "Island", "mountain": "Mountain",
    "cloud": "Cloud", "rain": "Rain", "snow": "Snow", "sun": "Sun",
    "flower": "Flower", "tree": "Tree", "grass": "Grass", "sky": "Sky",
    "happy": "Smile", "sad": "Sadness", "angry": "Anger", "scared": "Fear",
    "tired": "Fatigue", "excited": "Excitement", "bored": "Boredom",
    "lovely": "Beauty", "beautiful": "Beauty", "cute": "Cuteness",
    "cool": "Cool", "warm": "Warmth", "different": "Difference",
    "popular": "Popularity", "traditional": "Tradition", "wooden": "Wood",
    "shop": "Shop", "school": "School", "park": "Park", "zoo": "Zoo",
    "farm": "Farm", "circus": "Circus", "town": "Town", "village": "Village",
    "country": "Countryside", "garden": "Garden", "camp": "Camping",
    "dance": "Dance", "jump": "Jumping", "run": "Running", "sing": "Singing",
    "swim": "Swimming", "fly": "Flying", "climb": "Climbing", "eat": "Eating",
    "drink": "Drinking", "sleep": "Sleep", "read": "Reading", "write": "Writing",
    "draw": "Drawing", "paint": "Painting", "cook": "Cooking", "play": "Playing",
    "help": "Helping", "give": "Giving", "take": "Taking", "put on": "Putting on",
    "take off": "Taking off", "wear": "Wearing", "look at": "Looking",
    "see": "Seeing", "make": "Making", "open": "Opening", "close": "Closing",
    "walk": "Walking", "stand up": "Standing",
    "boat": "Boat", "car": "Car", "bus": "Bus", "bike": "Bicycle",
    "train": "Train", "plane": "Airplane",
    "book": "Book", "pen": "Pen", "pencil": "Pencil", "bag": "Bag",
    "camera": "Camera", "phone": "Smartphone", "computer": "Computer",
    "TV": "Television", "clock": "Clock", "watch": "Watch",
    "key": "Key", "umbrella": "Umbrella", "ball": "Ball",
    "gift": "Gift", "balloon": "Balloon", "swing": "Swing",
    "souvenir": "Souvenir", "radio": "Radio", "candle": "Candle",
    "party": "Party",
    "eye": "Eye", "ear": "Ear", "nose": "Nose", "hand": "Hand",
    "foot": "Foot", "head": "Head", "mouth": "Mouth", "teeth": "Teeth",
    "hair": "Hair",
    "table": "Table", "tree house": "Treehouse", "bird house": "Birdhouse",
    "green house": "Greenhouse", "country house": "Country house",
    "shelf": "Shelf", "toy box": "Toy box", "jack-in-the-box": "Jack-in-the-box",
    "puppet": "Puppet", "toy soldier": "Toy soldier", "doll": "Doll",
}

HEADERS = {"User-Agent": "Spotlight2AnkiDeckBuilder/1.0 (educational non-commercial use)"}

def clean_filename(word: str) -> str:
    clean = word.lower().strip().replace("`", "'").replace("'", "'").split("(")[0].strip()
    clean = clean.replace(" ", "_").replace("?", "").replace("!", "").replace(".", "").replace(",", "").replace("'", "")
    return clean

def search_wikimedia_commons(query: str):
    wiki_query = WIKI_QUERY_MAP.get(query, query)
    url = "https://commons.wikimedia.org/w/api.php"
    params = {"action": "query", "format": "json", "list": "search", "srsearch": f"{wiki_query} photo", "srlimit": 5, "srnamespace": 6}
    try:
        r = requests.get(url, params=params, headers=HEADERS, timeout=10)
        if r.status_code == 200:
            data = r.json()
            for sr in data.get("query", {}).get("search", []):
                title = sr.get("title", "")
                if title.startswith("File:"):
                    fi = get_wikimedia_file_info(title[5:])
                    if fi: return fi
    except Exception as e:
        print(f"  Commons error for '{query}': {e}")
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
    # Load existing attribution
    attribution = {}
    if os.path.exists(ATTRIBUTION_FILE):
        with open(ATTRIBUTION_FILE, encoding="utf-8", errors="ignore") as f:
            try:
                attribution = json.load(f)
            except:
                attribution = {}
    
    # Get words that already have images
    existing_images = set()
    for fname, meta in attribution.items():
        if meta.get("word"):
            existing_images.add(clean_filename(meta["word"]))
    
    # Find missing visual words
    words_to_search = []
    for word in MISSING_VISUAL_WORDS:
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
        
        print(f"[{idx}/{len(words_to_search)}] '{word}'", end=" ")
        
        result = search_wikimedia_commons(clean)
        
        if result and download_image(result["url"], jpg_path):
            attribution[f"{clean}.jpg"] = {"word": word, "source": "Wikimedia Commons", "url": result["url"], "license": result.get("license", "CC BY-SA")}
            print(f"-> Wikimedia Commons photo downloaded")
            downloaded += 1
        else:
            print("-> no photo found")
            skipped += 1
        
        time.sleep(0.5)
    
    with open(ATTRIBUTION_FILE, "w", encoding="utf-8") as f:
        json.dump(attribution, f, ensure_ascii=False, indent=2)
    
    print(f"\nDone! Downloaded: {downloaded}, Skipped: {skipped}")

if __name__ == "__main__":
    main()