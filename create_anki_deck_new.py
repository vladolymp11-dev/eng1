import genanki
import json
from pathlib import Path

WORDS_FILE = "words.json"
AUDIO_DIR = Path("media/audio")
IMAGES_DIR = Path("media/images")
OUTPUT_APKG = "Spotlight_2_Class.apkg"

DECK_ID = 2059400110
MODEL_ID = 1607392319
REVERSE_MODEL_ID = 1607392320
REVERSE_DECK_ID = 2059400111

DECK_NAME = "Spotlight 2 Class (English → Russian)"
REVERSE_DECK_NAME = "Spotlight 2 Class (Russian -> English)"
MODEL_NAME = "Spotlight2 Basic"
REVERSE_MODEL_NAME = "Spotlight2 Reverse"

THEMATIC_TAGS = {
    "brother": "family", "children": "family", "daddy": "family", "friend": "family",
    "grandma": "family", "grandpa": "family", "mummy": "family", "sister": "family",
    "mother": "family", "father": "family", "baby": "family", "boy": "family",
    "girl": "family", "man": "family", "woman": "family", "family": "family",
    "clown": "people", "magician": "people", "ballerina": "people",
    "he": "people", "she": "people", "they": "people", "people": "people",
    "bed": "home", "chair": "home", "home": "home", "house": "home", "table": "home",
    "door": "home", "window": "home", "bathroom": "home", "bedroom": "home",
    "living room": "home", "bath": "home", "garden": "home", "radio": "home",
    "tree house": "home", "shelf": "home", "toy box": "home",
    "country house": "home", "green house": "home", "bird house": "home",
    "apple": "food", "banana": "food", "biscuit": "food", "burger": "food",
    "chips": "food", "chocolate": "food", "sandwich": "food", "ice cream": "food",
    "milk": "food", "orange juice": "food", "pizza": "food", "bread": "food",
    "meat": "food", "pie": "food", "fruit": "food", "vegetable": "food", "dish": "food",
    "cake": "food", "cheese": "food", "egg": "food", "candle": "food",
    "orange": "food", "soup": "food", "water": "food", "tea": "food", "coffee": "food",
    "animal": "animals", "bird": "animals", "chimp": "animals", "fish": "animals",
    "frog": "animals", "horse": "animals", "cat": "animals", "dog": "animals",
    "rabbit": "animals", "bear": "animals", "lion": "animals", "tiger": "animals",
    "elephant": "animals", "monkey": "animals", "panda": "animals", "hamster": "animals",
    "parrot": "animals", "turtle": "animals", "goldfish": "animals",
    "teddy bear": "animals", "pet": "animals", "sheepdog": "animals",
    "doll": "toys", "ball": "toys", "jack-in-the-box": "toys", "toy": "toys",
    "puppet": "toys", "toy soldier": "toys", "toy box": "toys",
    "coat": "clothes", "hat": "clothes", "jacket": "clothes", "shorts": "clothes",
    "shoes": "clothes", "skirt": "clothes", "socks": "clothes", "T-shirt": "clothes",
    "jeans": "clothes", "clothes": "clothes", "boots": "clothes", "gloves": "clothes",
    "scarf": "clothes", "shirt": "clothes", "pants": "clothes", "dress": "clothes",
    "beach": "nature", "flower": "nature", "sea": "nature", "sun": "nature",
    "tree": "nature", "grass": "nature", "sky": "nature", "cloud": "nature",
    "rain": "nature", "snow": "nature", "island": "nature", "mountain": "nature",
    "river": "nature", "lake": "nature", "forest": "nature", "desert": "nature",
    "dance": "actions", "jump": "actions", "run": "actions", "sing": "actions",
    "swim": "actions", "fly": "actions", "climb": "actions", "eat": "actions",
    "drink": "actions", "sleep": "actions", "read": "actions", "write": "actions",
    "draw": "actions", "paint": "actions", "cook": "actions", "play": "actions",
    "help": "actions", "give": "actions", "take": "actions", "put on": "actions",
    "take off": "actions", "wear": "actions", "look at": "actions", "see": "actions",
    "make": "actions", "open": "actions", "close": "actions", "walk": "actions",
    "stand up": "actions", "sit down": "actions", "look at": "actions",
    "red": "colors", "blue": "colors", "green": "colors", "yellow": "colors",
    "black": "colors", "white": "colors", "brown": "colors", "orange": "colors",
    "pink": "colors", "purple": "colors", "grey": "colors", "dark hair": "colors",
    "fair hair": "colors",
    "one": "numbers", "two": "numbers", "three": "numbers", "four": "numbers",
    "five": "numbers", "six": "numbers", "seven": "numbers", "eight": "numbers",
    "nine": "numbers", "ten": "numbers",
    "shop": "places", "school": "places", "park": "places", "zoo": "places",
    "farm": "places", "circus": "places", "town": "places", "village": "places",
    "country": "places", "UK": "places", "Great Britain": "places", "Russia": "places",
    "southwest": "places", "Cornwall": "places", "camp": "places",
    "autumn": "seasons", "spring": "seasons", "summer": "seasons", "winter": "seasons",
    "birthday": "holidays", "party": "holidays", "holiday": "holidays",
    "boat": "vehicles", "car": "vehicles", "bus": "vehicles", "bike": "vehicles",
    "train": "vehicles", "plane": "vehicles",
    "book": "objects", "pen": "objects", "pencil": "objects", "bag": "objects",
    "camera": "objects", "phone": "objects", "computer": "objects", "TV": "objects",
    "clock": "objects", "watch": "objects", "key": "objects", "umbrella": "objects",
    "ball": "objects", "gift": "objects", "balloon": "objects", "swing": "objects",
    "souvenir": "objects", "candle": "objects", "party": "holidays",
    "happy": "emotions", "sad": "emotions", "angry": "emotions", "surprised": "emotions",
    "tired": "emotions", "bored": "emotions", "excited": "emotions", "scared": "emotions",
    "lovely": "emotions", "nice": "emotions", "beautiful": "emotions", "clever": "emotions",
    "wonderful": "emotions", "funny": "emotions", "cute": "emotions", "cool": "emotions",
    "warm": "emotions", "different": "emotions", "popular": "emotions",
    "traditional": "emotions", "wooden": "emotions",
    "eye": "body", "ear": "body", "nose": "body", "hand": "body",
    "foot": "body", "head": "body", "mouth": "body", "teeth": "body", "hair": "body",
}

CSS = """
.card {
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 22px;
    text-align: center;
    color: #2c3e50;
    background: linear-gradient(135deg, #fafafa 0%, #f0f4f8 100%);
    padding: 30px;
    line-height: 1.6;
}
.word { font-size: 36px; font-weight: 700; color: #1a5fb4; margin-bottom: 8px; text-shadow: 0 1px 2px rgba(26,95,180,0.1); }
.transcription { font-size: 20px; color: #555; font-style: italic; margin-bottom: 12px; }
.translation { font-size: 28px; font-weight: 600; color: #27ae60; margin-top: 15px; }
.unit-tag { font-size: 13px; color: #888; margin-top: 18px; padding: 4px 8px; background: #e8eef5; border-radius: 4px; display: inline-block; }
.thematic-tag { font-size: 11px; color: #666; margin-top: 10px; padding: 2px 6px; background: #f0f0f0; border-radius: 3px; display: inline-block; }
img { max-width: 100%; max-height: 300px; border-radius: 10px; margin-top: 15px; box-shadow: 0 3px 12px rgba(0,0,0,0.12); border: 1px solid #e0e0e0; }
.audio-btn { margin-top: 10px; }
hr { border: none; border-top: 2px solid #e8eef5; margin: 20px 0; }
.number-badge { display: inline-block; background: #1a5fb4; color: white; padding: 4px 12px; border-radius: 20px; font-size: 18px; font-weight: bold; margin-bottom: 10px; }
.color-badge { display: inline-block; width: 60px; height: 60px; border-radius: 10px; margin: 10px auto; box-shadow: 0 2px 6px rgba(0,0,0,0.15); }
"""

MODEL = genanki.Model(
    MODEL_ID,
    MODEL_NAME,
    fields=[
        {"name": "Word"},
        {"name": "Transcription"},
        {"name": "Translation"},
        {"name": "Audio"},
        {"name": "Image"},
        {"name": "Unit"},
    ],
    templates=[
        {
            "name": "Card 1: English -> Russian",
            "qfmt": """
<div class="word">{{Word}}</div>
<div class="transcription">{{Transcription}}</div>
<div class="audio-btn">{{Audio}}</div>
<div class="unit-tag">{{Unit}}</div>
""",
            "afmt": """
<div class="word">{{Word}}</div>
<div class="transcription">{{Transcription}}</div>
<hr>
<div class="translation">{{Translation}}</div>
{{Image}}
<div class="unit-tag">{{Unit}}</div>
""",
        },
    ],
    css=CSS,
)

REVERSE_MODEL = genanki.Model(
    REVERSE_MODEL_ID,
    REVERSE_MODEL_NAME,
    fields=[
        {"name": "Word"},
        {"name": "Transcription"},
        {"name": "Translation"},
        {"name": "Audio"},
        {"name": "Image"},
        {"name": "Unit"},
        {"name": "ThematicTags"},
    ],
    templates=[
        {
            "name": "Card 1: Russian -> English",
            "qfmt": """
<div class="translation">{{Translation}}</div>
<div class="unit-tag">{{Unit}}</div>
""",
            "afmt": """
<div class="word">{{Word}}</div>
<div class="transcription">{{Transcription}}</div>
<hr>
<div class="translation">{{Translation}}</div>
{{Image}}
<div class="unit-tag">{{Unit}}</div>
<div class="thematic-tag">{{ThematicTags}}</div>
<div class="audio-btn">{{Audio}}</div>
""",
        },
    ],
    css=CSS,
)

def find_audio_file(word: str, idx: int) -> str | None:
    safe = "".join(c for c in word if c.isalnum() or c in (" ", "-", "_", "'")).strip().replace(" ", "_")
    patterns = [
        f"{safe}_{idx}.mp3",
        f"{safe}_{idx+1}.mp3",
    ]
    for pattern in patterns:
        path = AUDIO_DIR / pattern
        if path.exists():
            return pattern
    for f in AUDIO_DIR.glob(f"{safe}_*.mp3"):
        return f.name
    return None

def find_image_file(word: str) -> str | None:
    clean = word.lower().strip().replace("`", "'").replace("'", "'").split("(")[0].strip()
    clean = clean.replace(" ", "_").replace("?", "").replace("!", "").replace(".", "").replace(",", "").replace("'", "")
    
    direct_name = f"{clean}.jpg"
    if (IMAGES_DIR / direct_name).exists():
        return direct_name
    return None

def sanitize_unit_tag(unit: str) -> str:
    tag = unit.lower()
    tag = tag.replace("`", "").replace("'", "").replace("?", "").replace("!", "")
    tag = tag.replace(" ", "_").replace(".", "").replace(",", "").replace("-", "_")
    tag = "".join(c for c in tag if c.isalnum() or c == "_")
    while "__" in tag:
        tag = tag.replace("__", "_")
    return tag.strip("_")[:50]

def main():
    with open(WORDS_FILE, encoding="utf-8") as f:
        entries = json.load(f)

    deck = genanki.Deck(DECK_ID, DECK_NAME)
    reverse_deck = genanki.Deck(REVERSE_DECK_ID, REVERSE_DECK_NAME)
    package = genanki.Package([deck, reverse_deck])

    media_files = []

    print(f"Creating Anki deck with {len(entries)} cards (forward + reverse)...")

    for idx, entry in enumerate(entries, 1):
        word = entry["word"]
        transcription = entry["transcription"]
        translation = entry["translation"]
        unit = entry["unit"]
        unit_idx = entry["unit_index"]
        
        thematic_tag = THEMATIC_TAGS.get(word.lower().strip(), "general")

        audio_file = find_audio_file(word, idx)
        if not audio_file:
            raise FileNotFoundError(f"No audio file found for card: {word}")
        audio_field = f"[sound:{audio_file}]" if audio_file else ""
        if audio_file:
            media_files.append(str(AUDIO_DIR / audio_file))

        image_file = find_image_file(word)
        if not image_file:
            raise FileNotFoundError(f"No matching image file found for card: {word}")
        image_field = f'<img src="{image_file}">' if image_file else ""
        if image_file:
            media_files.append(str(IMAGES_DIR / image_file))

        unit_tag = f"spotlight2_unit{unit_idx:02d}_{sanitize_unit_tag(unit)}"

        # Forward card
        note = genanki.Note(
            model=MODEL,
            fields=[word, transcription, translation, audio_field, image_field, unit],
            tags=[unit_tag, "spotlight2", "grade2"],
            guid=genanki.guid_for(word, str(unit_idx)),
        )
        deck.add_note(note)

        # Reverse card
        rev_note = genanki.Note(
            model=REVERSE_MODEL,
            fields=[word, transcription, translation, audio_field, image_field, unit, thematic_tag],
            tags=[unit_tag, "spotlight2", "grade2", "reverse"],
            guid=genanki.guid_for(word + "_rev", str(unit_idx)),
        )
        reverse_deck.add_note(rev_note)

        if idx % 50 == 0:
            print(f"  Added {idx} cards...")

    package.media_files = media_files

    print(f"Writing {OUTPUT_APKG} with {len(media_files)} media files...")
    package.write_to_file(OUTPUT_APKG)
    print(f"Done! Deck saved as {OUTPUT_APKG}")
    print(f"  Forward cards: {len(entries)}")
    print(f"  Reverse cards: {len(entries)}")
    print(f"  Media files: {len(media_files)}")

if __name__ == "__main__":
    main()