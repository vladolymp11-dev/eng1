#!/usr/bin/env python3
import json, requests, time, os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO

WORDS_FILE = "words.json"
IMAGES_DIR = Path("media/images")
ATTRIBUTION_FILE = "media/image_attribution.json"
HEADERS = {"User-Agent": "Spotlight2AnkiDeckBuilder/1.0 (educational non-commercial use)"}

VISUAL_WORDS = {
    "brother", "children", "daddy", "friend", "grandma", "grandpa", "mummy", "sister",
    "mother", "father", "baby", "boy", "girl", "man", "woman", "family", "clown", "magician",
    "ballerina", "he", "she", "they", "people",
    "bed", "chair", "home", "house", "table", "door", "window", "bathroom", "bedroom",
    "living room", "bath", "garden", "radio", "tree house", "shelf", "toy box",
    "country house", "green house", "bird house",
    "apple", "banana", "biscuit", "burger", "chips", "chocolate", "sandwich", "ice cream",
    "milk", "orange juice", "pizza", "bread", "meat", "pie", "fruit", "vegetable", "dish",
    "cake", "cheese", "egg", "candle", "orange", "soup", "water", "tea", "coffee",
    "animal", "bird", "chimp", "fish", "frog", "horse", "cat", "dog", "rabbit", "bear",
    "lion", "tiger", "elephant", "monkey", "panda", "hamster", "parrot", "turtle",
    "goldfish", "teddy bear", "pet", "sheepdog",
    "doll", "ball", "jack-in-the-box", "toy", "puppet", "toy soldier",
    "coat", "hat", "jacket", "shorts", "shoes", "skirt", "socks", "T-shirt", "jeans",
    "clothes", "boots", "gloves", "scarf", "shirt", "pants", "dress",
    "beach", "flower", "sea", "sun", "tree", "grass", "sky", "cloud", "rain", "snow",
    "island", "mountain", "river", "lake", "forest", "desert",
    "dance", "jump", "run", "sing", "swim", "fly", "climb", "eat", "drink", "sleep",
    "read", "write", "draw", "paint", "cook", "play", "help", "give", "take", "put on",
    "take off", "wear", "look at", "see", "make", "open", "close", "walk", "stand up",
    "eye", "ear", "nose", "hand", "foot", "head", "mouth", "teeth", "hair",
    "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
    "shop", "school", "park", "zoo", "farm", "circus", "town", "village", "country",
    "UK", "Great Britain", "Russia", "southwest", "Cornwall",
    "autumn", "spring", "summer", "winter", "birthday", "party", "holiday",
    "boat", "car", "bus", "bike", "train", "plane",
    "book", "pen", "pencil", "bag", "camera", "phone", "computer", "TV", "clock", "watch",
    "key", "umbrella", "ball", "gift", "balloon", "swing", "souvenir",
    "happy", "sad", "angry", "surprised", "tired", "bored", "excited", "scared",
    "lovely", "nice", "beautiful", "clever", "wonderful", "funny", "cute", "cool",
    "warm", "different", "popular", "traditional", "wooden",
    "red", "blue", "green", "yellow", "black", "white", "brown", "orange", "pink",
    "purple", "grey", "dark hair", "fair hair",
}

WIKI_QUERY_MAP = {
    "nice": "Nice (adjective)", "lovely": "Lovely (adjective)", "beautiful": "Beauty",
    "clever": "Intelligence", "wonderful": "Wonder", "funny": "Humor", "cool": "Cool (aesthetic)",
    "warm": "Warmth", "different": "Difference", "popular": "Popularity", "traditional": "Tradition",
    "wooden": "Wood", "dark hair": "Hair color", "fair hair": "Blond hair",
    "mummy": "Mother", "grandma": "Grandmother", "grandpa": "Grandfather",
    "stand up": "Standing up", "sit down": "Sitting down", "look at": "Looking",
    "put on": "Putting on clothes", "take off": "Taking off clothes",
    "how_are_you": "Greeting", "what_is_your_name": "Introduction",
    "tree house": "Treehouse", "bird house": "Birdhouse", "green house": "Greenhouse",
    "country house": "Country house", "jack-in-the-box": "Jack-in-the-box toy",
    "ice cream": "Ice cream", "orange juice": "Orange juice", "t-shirt": "T-shirt",
    "jacket": "Jacket", "coat": "Coat", "radio": "Radio receiver",
    "phone": "Smartphone", "computer": "Computer", "tv": "Television",
    "camera": "Camera", "clock": "Clock", "watch": "Watch",
    "key": "Key (lock)", "umbrella": "Umbrella", "bag": "Bag",
    "door": "Door", "window": "Window", "garden": "Garden",
    "bathroom": "Bathroom", "bedroom": "Bedroom", "living room": "Living room",
    "bath": "Bathtub", "birthday": "Birthday", "candle": "Candle", "party": "Party",
    "circus": "Circus", "zoo": "Zoo", "farm": "Farm", "park": "Park",
    "shop": "Shop", "school": "School", "town": "Town", "village": "Village",
    "island": "Island", "mountain": "Mountain", "forest": "Forest", "desert": "Desert",
    "beach": "Beach", "sea": "Sea", "river": "River", "lake": "Lake",
    "spring": "Spring (season)", "summer": "Summer", "autumn": "Autumn", "winter": "Winter",
    "apple": "Apple", "banana": "Banana", "bread": "Bread", "milk": "Milk",
    "cheese": "Cheese", "egg": "Egg", "burger": "Hamburger", "chips": "French fries",
    "chocolate": "Chocolate", "pizza": "Pizza", "sandwich": "Sandwich",
    "fruit": "Fruit", "vegetable": "Vegetable", "meat": "Meat", "pie": "Pie",
    "cake": "Cake", "biscuit": "Biscuit", "ball": "Ball", "book": "Book",
    "pen": "Pen", "pencil": "Pencil", "cat": "Cat", "dog": "Dog", "bird": "Bird",
    "fish": "Fish", "horse": "Horse", "elephant": "Elephant", "lion": "Lion",
    "tiger": "Tiger", "bear": "Bear", "monkey": "Monkey", "rabbit": "Rabbit",
    "frog": "Frog", "chimp": "Chimpanzee", "balloon": "Balloon", "gift": "Gift",
    "swing": "Swing (seat)", "souvenir": "Souvenir", "bed": "Bed", "chair": "Chair",
    "table": "Table", "house": "House", "home": "Home", "radio": "Radio",
    "clock": "Clock", "watch": "Watch", "phone": "Phone", "computer": "Computer",
    "tv": "Television", "camera": "Camera", "key": "Key", "umbrella": "Umbrella",
    "bag": "Bag", "happy": "Happiness", "sad": "Sadness", "angry": "Anger",
    "tired": "Fatigue", "bored": "Boredom", "excited": "Excitement", "scared": "Fear",
    "cute": "Cuteness", "cool": "Cool", "lovely": "Lovely", "nice": "Nice",
    "beautiful": "Beauty", "clever": "Cleverness", "wonderful": "Wonder",
    "funny": "Funny", "different": "Different", "popular": "Popular",
    "traditional": "Traditional", "wooden": "Wooden",
    "red": "Red", "blue": "Blue", "green": "Green", "yellow": "Yellow",
    "black": "Black", "white": "White", "brown": "Brown", "orange": "Orange",
    "pink": "Pink", "purple": "Purple", "grey": "Grey",
}

HEADERS = {"User-Agent": "Spotlight2AnkiDeckBuilder/1.0 (educational non-commercial use)"}

def clean_filename(word):
    clean = word.lower().strip().replace("`", "'").replace("'", "'").split("(")[0].strip()
    clean = clean.replace(" ", "_").replace("?", "").replace("!", "").replace(".", "").replace(",", "").replace("'", "")
    return clean

def generate_number_card(num_str):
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

def generate_color_square(color_name, hex_color):
    img = Image.new("RGB", (400, 400), hex_color)
    draw = ImageDraw.Draw(img)
    draw.text((200, 200), color_name.capitalize(), fill="white" if color_name != "white" else "black", anchor="mm")
    buf = BytesIO()
    img.save(buf, format="JPEG", quality=90)
    return buf.getvalue()

def get_wiki_thumbnail(query):
    wiki_title = WIKI_QUERY_MAP.get(query, query.capitalize())
    url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{requests.utils.quote(wiki_title)}"
    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
        if r.status_code == 200:
            data = r.json()
            thumb = data.get("thumbnail")
            if thumb and thumb.get("source"):
                return {"url": thumb["source"], "title": data.get("title", ""), "source": "Wikipedia REST API", "license": "CC BY-SA"}
    except Exception as e:
        print(f"  Wiki error for {query}: {e}")
    return None

def download_image(url, save_path):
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
    
    all_words = [entry["word"] for entry in words_data]
    unique_words = list(dict.fromkeys(all_words))
    
    for f in IMAGES_DIR.glob("*.jpg"):
        f.unlink()
    for f in IMAGES_DIR.glob("*.png"):
        f.unlink()
    
    attribution = {}
    downloaded = 0
    skipped = 0
    numbers = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]
    colors_map = {"red": "#FF0000", "blue": "#0000FF", "green": "#00AA00", "yellow": "#FFFF00", "black": "#000000", "white": "#FFFFFF", "brown": "#8B4513", "orange": "#FFA500", "pink": "#FF69B4", "purple": "#800080", "grey": "#808080", "dark hair": "#3D2B1F", "fair hair": "#F5D0A9"}
    
    abstract_words = {"and", "go", "goodbye", "hello", "how are you?", "i", "let's", "me", "my", "what's your name?", "you", "in", "it", "on", "our", "their", "them", "us", "very", "want", "sit down", "stand up", "look at", "nice", "yes", "no", "where", "too", "make", "lovely", "please", "thank you!", "fine, thanks!", "what's this?", "how old are you?", "what's your favourite food?", "what's the weather like?", "they", "he", "she"}
    
    for idx, word in enumerate(unique_words, 1):
        clean = clean_filename(word)
        jpg_path = IMAGES_DIR / f"{clean}.jpg"
        
        print(f"[{idx}/{len(unique_words)}] '{word}'", end=" ")
        
        if clean in numbers:
            num_map = {"one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10"}
            content = generate_number_card(num_map.get(clean, clean))
            with open(jpg_path, "wb") as f:
                f.write(content)
            attribution[f"{clean}.jpg"] = {"word": word, "source": "generated_number_card", "license": "Public Domain"}
            print("-> generated number card")
            downloaded += 1
            continue
            
        if clean in colors_map:
            content = generate_color_square(clean, colors_map[clean])
            with open(jpg_path, "wb") as f:
                f.write(content)
            attribution[f"{clean}.jpg"] = {"word": word, "source": "color_square", "license": "Public Domain"}
            print("-> color square")
            downloaded += 1
            continue
            
        if clean in abstract_words:
            print("-> abstract (no image)")
            skipped += 1
            continue
            
        if clean in VISUAL_WORDS:
            result = get_wiki_thumbnail(clean)
            source = "Wikipedia REST API"
            
            if result and download_image(result["url"], jpg_path):
                attribution[f"{clean}.jpg"] = {"word": word, "source": source, "url": result["url"], "license": result.get("license", "CC BY-SA")}
                print(f"-> {source} photo downloaded")
                downloaded += 1
            else:
                print("-> no photo found (skipped)")
                skipped += 1
        else:
            print("-> not visual (no image)")
            skipped += 1
        time.sleep(0.3)
        
    with open(ATTRIBUTION_FILE, "w", encoding="utf-8") as f:
        json.dump(attribution, f, ensure_ascii=False, indent=2)
        
    print(f"\nDone! Downloaded: {downloaded}, Skipped: {skipped}, Total words: {len(unique_words)}")

if __name__ == "__main__":
    main()
