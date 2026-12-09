import json
import os
from pathlib import Path

WORDS_FILE = "words.json"
IMAGES_DIR = Path("media/images")
ATTRIBUTION_FILE = "media/image_attribution.json"

with open(WORDS_FILE, encoding="utf-8") as f:
    entries = json.load(f)

with open(ATTRIBUTION_FILE, encoding="utf-8") as f:
    attribution = json.load(f)

# Find 'friend' entry
for e in entries:
    if "friend" in e["word"].lower():
        print("Entry:", e)
        break

# Test find_image_file logic
word = "friend"
clean = word.lower().strip().replace("`", "'").replace("\u2019", "'").split("(")[0].strip()
clean = clean.replace(" ", "_").replace("?", "").replace("!", "").replace(".", "").replace(",", "").replace("'", "")
print(f"Clean: {clean}")
print(f"Direct .png exists: {(IMAGES_DIR / f'{clean}.png').exists()}")
print(f"Files in dir starting with {clean}: {[f for f in os.listdir(IMAGES_DIR) if f.startswith(clean)]}")

# Check what words from entries DO have images
print("\n--- Words with images ---")
for e in entries:
    w = e["word"]
    cw = w.lower().strip().replace("`", "'").replace("\u2019", "'").split("(")[0].strip()
    cw = cw.replace(" ", "_").replace("?", "").replace("!", "").replace(".", "").replace(",", "").replace("'", "")
    if (IMAGES_DIR / f"{cw}.png").exists():
        print(f"  {w} -> {cw}.png")