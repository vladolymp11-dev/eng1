import json
import requests
import io
from pathlib import Path
from PIL import Image, ImageDraw

WORDS_FILE = "words.json"
IMAGES_DIR = Path("media/images")
ATTRIBUTION_FILE = "media/image_attribution.json"
OPENCLIPART_API = "https://api.openclipart.org/search/query/"
TWEMOJI_CDN = "https://raw.githubusercontent.com/twitter/twemoji/master/assets/72x72/{code}.png"

COLORS = {
    "red": "#FF0000", "blue": "#0000FF", "green": "#00AA00",
    "yellow": "#FFFF00", "black": "#000000", "white": "#FFFFFF",
    "brown": "#8B4513", "orange": "#FFA500", "pink": "#FF69B4",
    "purple": "#800080", "grey": "#808080", "gray": "#808080",
}

EMOJI_MAP = {
    "happy": "1f60a", "sad": "1f622", "like": "1f44d", "love": "2764",
    "cool": "1f60e", "cute": "1f97a", "beautiful": "1f338", "magic": "2728",
    "windy": "1f4a8", "cold": "2744", "sun": "2600", "sea": "1f30a",
    "rain": "1f327", "snow": "2603", "flower": "1f339", "tree": "1f333",
    "cat": "1f408", "dog": "1f415", "bird": "1f426", "fish": "1f41f",
    "apple": "1f34e", "banana": "1f34c", "bread": "1f35e", "cake": "1f382",
    "chocolate": "1f36b", "milk": "1f95b", "cheese": "1f9c0", "egg": "1f95a",
    "bed": "1f6cf", "chair": "1f6c1", "table": "1f6d2", "house": "1f3e0",
    "home": "1f3e0", "school": "1f3eb", "book": "1f4d6", "pen": "1f58a",
    "pencil": "1f4dd", "ball": "1f3be", "toy": "1f3ae", "car": "1f697",
    "bus": "1f68c", "train": "1f682", "plane": "1f6eb", "boat": "1f6a2",
    "mom": "1f469", "dad": "1f468", "baby": "1f476", "boy": "1f466",
    "girl": "1f467", "man": "1f468", "woman": "1f469", "king": "1f464",
    "queen": "1f465", "doctor": "1f469", "teacher": "1f469",
    "firefighter": "1f469", "police": "1f469",
    "angry": "1f620", "surprised": "1f62e", "thinking": "1f914",
    "sleeping": "1f634", "laughing": "1f606", "running": "1f3c3",
    "walking": "1f6b6", "jumping": "1f3c3", "swimming": "1f3ca",
    "dancing": "1f37a", "singing": "1f3a4", "playing": "1f3ae",
    "reading": "1f4d6", "writing": "1f58a", "eating": "1f374",
    "drinking": "1f377", "cooking": "1f373", "cleaning": "1f6e1",
    "washing": "1f9ef", "brushing": "1f489", "smiling": "1f642",
    "waving": "1f44b", "clapping": "1f44f", "thumbs up": "1f44d",
    "friend": "1f9d1", "family": "1f46a", "mother": "1f469", "father": "1f468",
    "sister": "1f467", "brother": "1f466", "grandma": "1f475", "grandpa": "1f474",
    "mummy": "1f469", "daddy": "1f468", "children": "1f467", "baby": "1f476",
    "stand": "1f6b6", "sit": "1f9d1", "down": "2b07", "up": "2b06",
    "look": "1f440", "at": "1f449", "see": "1f440", "hear": "1f442",
    "listen": "1f442", "speak": "1f5e3", "talk": "1f5e3", "say": "1f5e3",
    "tell": "1f5e3", "ask": "2753", "answer": "1f4ac", "reply": "1f4ac",
    "write": "1f58a", "read": "1f4d6", "draw": "1f3a8", "paint": "1f3a8",
    "make": "1f527", "do": "1f527", "go": "1f6b6", "come": "1f6b6",
    "walk": "1f6b6", "run": "1f3c3", "jump": "1f3c3", "skip": "1f3c3",
    "hop": "1f3c3", "dance": "1f37a", "sing": "1f3a4", "play": "1f3ae",
    "work": "1f4bb", "study": "1f4da", "learn": "1f4da", "teach": "1f9d1",
    "help": "1f64f", "open": "1f513", "close": "1f512", "turn": "1f504",
    "on": "1f518", "off": "1f519", "put": "1f4be", "take": "1f4be",
    "give": "1f4ac", "get": "1f4be", "have": "1f4be", "hold": "1f4be",
    "keep": "1f4be", "find": "1f50d", "look for": "1f50d", "search": "1f50d",
    "lose": "1f62d", "win": "1f3c6", "lose": "1f62d",
    "heart": "2764", "star": "1f31f", "moon": "1f319", "cloud": "1f324",
    "rainbow": "1f308", "umbrella": "1f3aa", "shoe": "1f461", "sock": "1f461",
    "dress": "1f457", "skirt": "1f459", "shirt": "1f455", "pants": "1f463",
    "hat": "1f452", "bag": "1f45c", "watch": "1f48a", "ring": "1f48d",
    "phone": "1f4f1", "computer": "1f4bb", "tv": "1f4fa", "radio": "1f4fb",
    "camera": "1f4f7", "clock": "23f0", "calendar": "1f4c5",
    "money": "1f4b5", "gift": "1f381", "candle": "1f56f", "balloon": "1f388",
    "party": "1f389", "music": "1f3b5", "guitar": "1f3b8", "piano": "1f3b9",
    "drum": "1f941", "violin": "1f3bb", "trumpet": "1f3ba",
    "door": "1f6aa", "window": "1f303", "wall": "1f6f1", "floor": "1f6f1",
    "kitchen": "1f373", "bedroom": "1f6cf", "bathroom": "1f6c0",
    "living room": "1f6c1", "garden": "1f331", "park": "1f3d1",
    "beach": "1f3d6", "ocean": "1f30a", "river": "1f30a", "lake": "1f30a",
    "mountain": "1f3d4", "forest": "1f332", "desert": "1f3dc",
    "island": "1f3dd", "city": "1f3d9", "town": "1f3d9", "village": "1f3d9",
    "country": "1f3d9", "road": "1f6e4", "bridge": "1f4e3", "shop": "1f3ed",
    "store": "1f3ed", "market": "1f3ed", "restaurant": "1f374",
    "hospital": "1f3e5", "university": "1f3eb", "library": "1f4da",
    "church": "1f6d0", "mosque": "1f54c", "temple": "1f54c",
    "airport": "1f6e7", "station": "1f689", "bank": "1f3e6",
    "post office": "1f4e4", "gym": "1f3cb", "stadium": "1f3df",
    "cinema": "1f3ac", "theater": "1f3ad", "museum": "1f3ea",
    "zoo": "1f996", "farm": "1f33e", "factory": "1f3ed",
    "office": "1f4bb", "hotel": "1f3e8", "motel": "1f3e8",
    "camp": "1f3d5", "tent": "1f3d5", "cabin": "1f3e0",
    "castle": "1f3f0", "palace": "1f3f0", "tower": "1f5fc",
    "pyramid": "1f3e2", "statue": "1f518", "monument": "1f518",
    "fountain": "1f300", "well": "1f300", "stream": "1f30a",
    "waterfall": "1f30a", "spring": "1f331",
    "today": "1f4c5", "tomorrow": "1f4c5", "yesterday": "1f4c5",
    "morning": "1f303", "afternoon": "1f303", "evening": "1f303", "night": "1f319",
    "monday": "1f4c6", "tuesday": "1f4c6", "wednesday": "1f4c6",
    "thursday": "1f4c6", "friday": "1f4c6", "saturday": "1f4c6", "sunday": "1f4c6",
    # ---- Additional mappings for missing words ----
    "fine_thanks": "1f60a", "goodbye": "1f44b", "hello": "1f44b",
    "how_are_you": "1f642", "lets": "1f91d", "what_is_your_name": "2753",
    "sit_down": "1f9d1", "stand_up": "1f9d1", "look_at": "1f440",
    "meet": "1f91d", "eat": "1f374", "swim": "1f3ca", "can": "1f44d",
    "climb": "1f9d7", "fly": "1f4a8", "dance": "1f37a", "sing": "1f3a4",
    "play": "1f3ae", "read": "1f4d6", "write": "1f58a", "draw": "1f3a8",
    "put_on": "1f9e5", "take_off": "1f9e5", "wear": "1f455",
    "want": "1f449", "help": "1f64f", "open": "1f513", "close": "1f512",
    "give": "1f4ac", "take": "1f4be", "get": "1f4be", "find": "1f50d",
    "search": "1f50d", "look_for": "1f50d", "pick": "1f517", "grow": "1f331",
    "colour": "1f308", "lovely": "2764", "nice": "1f44d", "our": "1f91d",
    "yes": "1f44d", "no": "1f44e", "where": "1f50d", "clever": "1f914",
    "wonderful": "2728", "pretty": "2764", "very": "1f44d", "yummy": "1f60b",
    "funny": "1f606", "different": "1f504", "popular": "1f44d",
    "crazy_about": "2764", "especially": "2728", "all_kinds_of": "1f389",
    "traditional": "1f3e0", "wooden": "1f333", "warm": "1f525",
    "eye": "1f441", "ear": "1f442", "nose": "1f443",
    "they": "1f465", "us": "1f465", "their": "1f465", "them": "1f465",
    "his": "1f468", "people": "1f465",
    "animal": "1f431", "chimp": "1f435", "frog": "1f438", "horse": "1f434",
    "bird": "1f426", "fish": "1f41f", "cat": "1f408", "dog": "1f415",
    "pet": "1f429", "sheepdog": "1f415",
    "biscuit": "1f36a", "burger": "1f354", "chips": "1f35f",
    "sandwich": "1f96a", "pizza": "1f355", "ice_cream": "1f368",
    "orange_juice": "1f96d", "pie": "1f36e", "fruit": "1f34e",
    "vegetable": "1f966", "meat": "1f356", "bread": "1f35e",
    "cake": "1f382", "chocolate": "1f36b", "milk": "1f95b",
    "cheese": "1f9c0", "egg": "1f95a", "candle": "1f56f",
    "one": "0031-20e3", "two": "0032-20e3", "three": "0033-20e3", "four": "0034-20e3",
    "five": "0035-20e3", "six": "0036-20e3", "seven": "0037-20e3", "eight": "0038-20e3",
    "nine": "0039-20e3", "ten": "1f51f",
    "living_room": "1f6c1", "bath": "1f6c0", "tree_house": "1f333",
    "bird_house": "1f333", "green_house": "1f3e0", "country_house": "1f3e0",
    "circus": "1f3aa", "zoo": "1f996", "farm": "1f33e", "park": "1f3d1",
    "beach": "1f3d6", "seaside": "1f3d6", "mountain": "1f3d4",
    "forest": "1f332", "island": "1f3dd", "city": "1f3d9",
    "town": "1f3d9", "village": "1f3d9", "shop": "1f3ed",
    "store": "1f3ed", "school": "1f3eb", "home": "1f3e0",
    "house": "1f3e0", "garden": "1f331", "southwest": "1f5fa",
    "north": "1f5fa", "south": "1f5fa", "uk": "1f1ec1f1e7",
    "great_britain": "1f1ec1f1e7", "english": "1f1ec1f1e7",
    "russia": "1f1f71f1fa", "russian": "1f1f71f1fa",
    "its_hot": "1f525", "its_cold": "2744", "its_raining": "1f327",
    "its_sunny": "2600", "its_windy": "1f4a8", "whats_the_weather_like": "1f324",
    "autumn": "1f341", "summer": "2600", "winter": "2744", "spring": "1f331",
    "coat": "1f9e5", "jacket": "1f9e5", "shorts": "1f456", "jeans": "1f456",
    "shoes": "1f460", "socks": "1f9e6", "t_shirt": "1f455", "dress": "1f457",
    "skirt": "1f459", "shirt": "1f455", "pants": "1f463", "hat": "1f452",
    "teddy_bear": "1f9f8", "toy_box": "1f9ae", "toy_soldier": "1f9f8",
    "doll": "1f9ff", "puppet": "1f9f8", "ballerina": "1f483",
    "jack_in_the_box": "1f3ae", "magician": "1f9d9", "clown": "1f921",
    "swing": "1f3ad", "shelf": "1f4da", "souvenir": "1f381",
    "gift": "1f381", "balloon": "1f388", "party": "1f389",
    "today": "1f4c5", "birthday": "1f382", "holiday": "1f383",
    "how_old_are_you": "2753", "whats_this": "2753", "whats_your_name": "2753",
    "whats_your_favourite_food": "1f374", "what_is_your_name": "2753",
    "please": "1f64f", "thank_you": "1f64f", "too": "2b06",
    "down": "2b07", "up": "2b06", "under": "2b07", "lie": "1f634",
    "song": "1f3b5", "music": "1f3b5", "magic": "2728", "gnome": "1f9da",
    "camp": "1f3d5", "cool": "1f60e", "have_fun": "1f389",
    "dark_hair": "1f471", "fair_hair": "1f471", "fine_thanks": "1f60a",
    "goodbye": "1f44b", "hello": "1f44b", "how_are_you": "1f642",
    "lets": "1f91d", "my": "1f44d", "whats_your_name": "2753", "you": "1f449",
    "in": "2194", "it": "1f449", "on": "1f518", "off": "1f519",
    "make": "1f527", "do": "1f527", "go": "1f6b6", "come": "1f6b6",
    "walk": "1f6b6", "run": "1f3c3", "jump": "1f3c3", "hop": "1f3c3",
    "sleep": "1f634", "wake_up": "1f303", "brush_teeth": "1f489",
    "wash_hands": "1f9ef", "cook": "1f373", "drink": "1f377",
    # ---- Remaining words that can have emojis ----
    "and": "2795", "fine_thanks": "1f60a", "how_are_you": "1f642",
    "lets": "1f91d", "whats_your_name": "2753", "sit_down": "1f9d1",
    "stand_up": "1f9d1", "look_at": "1f440", "tree_house": "1f333",
    "whats_this": "2753", "he": "1f468", "she": "1f467",
    "living_room": "1f6c1", "how_old_are_you": "2753", "ten": "1f51f",
    "thank_you": "1f64f", "whats_your_favourite_food": "1f374",
    "ice_cream": "1f368", "orange_juice": "1f96d", "have_fun": "1f389",
    "teddy_bear": "1f9f8", "toy_box": "1f9ae", "toy_soldier": "1f9f8",
    "dark_hair": "1f471", "fair_hair": "1f471", "jack_in_the_box": "1f3ae",
    "its_hot": "1f525", "its_raining": "1f327", "its_sunny": "2600",
    "put_on": "1f9e5", "take_off": "1f9e5", "whats_the_weather_like": "1f324",
    "its_cold": "2744", "its_windy": "1f4a8", "t_shirt": "1f455",
    "english": "1f1ec1f1e7", "bird_house": "1f333", "green_house": "1f3e0",
    "uk": "1f1ec1f1e7", "dish": "1f374", "crazy_about": "2764",
    "all_kinds_of": "1f389", "clothes": "1f457", "great_britain": "1f1ec1f1e7",
    "country_house": "1f3e0", "russia": "1f1f71f1fa", "russian": "1f1f71f1fa",
}

def clean_word(word: str) -> str:
    w = word.lower().strip().replace("`", "'").replace("’", "'")
    w = w.split("(")[0].strip()
    return w

def generate_color_square(color_name: str, hex_color: str) -> bytes:
    img = Image.new("RGB", (200, 200), hex_color)
    draw = ImageDraw.Draw(img)
    draw.text((100, 100), color_name.capitalize(), fill="white", anchor="mm")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()

def download_openclipart(query: str) -> bytes | None:
    try:
        r = requests.get(OPENCLIPART_API, params={"query": query, "format": "json"}, timeout=20)
        if r.status_code != 200:
            return None
        data = r.json()
        clips = data.get("clips", [])
        if not clips:
            return None
        png_url = clips[0].get("png_url")
        if not png_url:
            return None
        r2 = requests.get(png_url, timeout=20)
        if r2.status_code == 200:
            return r2.content
    except Exception as e:
        print("  [Openclipart error]", query, e)
    return None

def download_emoji(codepoint: str) -> bytes | None:
    url = TWEMOJI_CDN.format(code=codepoint.lower())
    try:
        r = requests.get(url, timeout=20)
        if r.status_code == 200:
            return r.content
    except Exception as e:
        print("  [Emoji download error]", codepoint, e)
    return None

def main():
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)

    with open(WORDS_FILE, encoding="utf-8") as f:
        entries = json.load(f)

    unique_words = {}
    for idx, e in enumerate(entries):
        w = clean_word(e["word"])
        if w and w not in unique_words:
            unique_words[w] = idx

    print("Unique words to process:", len(unique_words))

    attribution = {}
    downloaded = 0
    skipped = 0

    for idx, (word, entry_idx) in enumerate(unique_words.items(), 1):
        print(f"[{idx}/{len(unique_words)}] '{word}'", end=" ")

        if len(word) < 2:
            print("-> skipped (too short)")
            skipped += 1
            continue

        content = None
        source = None
        source_info = {}

        if word in COLORS:
            content = generate_color_square(word, COLORS[word])
            source = "local_generated"
            source_info = {"type": "color_square", "hex": COLORS[word], "color": word}

        elif word in EMOJI_MAP:
            content = download_emoji(EMOJI_MAP[word])
            source = "twemoji"
            source_info = {"type": "emoji", "codepoint": EMOJI_MAP[word], "char": EMOJI_MAP[word]}

        else:
            content = download_openclipart(word)
            source = "openclipart"
            source_info = {"type": "clipart", "query": word}

        if content:
            filename = f"{word}.png"
            dest = IMAGES_DIR / filename
            with open(dest, "wb") as f:
                f.write(content)
            attribution[filename] = {
                "word": word,
                "source": source,
                "source_info": source_info,
            }
            downloaded += 1
            print(f"-> {source} ({len(content)} bytes)")
        else:
            print("-> no image found")
            skipped += 1

    with open(ATTRIBUTION_FILE, "w", encoding="utf-8") as f:
        json.dump(attribution, f, ensure_ascii=False, indent=2)

    print("\nDone. Downloaded/generated:", downloaded, "Skipped:", skipped)
    print("Attribution saved to", ATTRIBUTION_FILE)

if __name__ == "__main__":
    main()