import json
import os
from pathlib import Path

WORDS_FILE = "words.json"
IMAGES_DIR = Path("media/images")

with open(WORDS_FILE, encoding="utf-8") as f:
    entries = json.load(f)

print("Total entries:", len(entries))

missing = []
has_image = []

for e in entries:
    word = e["word"]
    clean = word.lower().strip().replace("`", "'").replace("\u2019", "'").split("(")[0].strip()
    clean = clean.replace(" ", "_").replace("?", "").replace("!", "").replace(".", "").replace(",", "").replace("'", "")
    
    if (IMAGES_DIR / f"{clean}.png").exists():
        has_image.append((word, clean))
    else:
        missing.append((word, clean))

print(f"\nHas images: {len(has_image)}")
print(f"Missing images: {len(missing)}")

print("\n--- MISSING ---")
for word, clean in missing:
    print(f"  {word} -> {clean}")

# Save missing list for reference
with open("missing_images.txt", "w", encoding="utf-8") as f:
    for word, clean in missing:
        f.write(f"{word} -> {clean}\n")

print("\nMissing list saved to missing_images.txt")