import json
import os
import time
from pathlib import Path
from gtts import gTTS

WORDS_FILE = "words.json"
AUDIO_DIR = Path("media/audio")
LANG = "en"
TLD = "com"  # Google TTS top-level domain (com, co.uk, com.au, etc.)

def clean_filename(text: str) -> str:
    """Create a safe filename from text."""
    safe = "".join(c for c in text if c.isalnum() or c in (" ", "-", "_", "'")).strip()
    safe = safe.replace(" ", "_")
    return safe[:100]  # limit length

def main():
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)

    with open(WORDS_FILE, encoding="utf-8") as f:
        entries = json.load(f)

    print(f"Generating audio for {len(entries)} entries...")
    generated = 0
    skipped = 0
    errors = 0

    for idx, entry in enumerate(entries, 1):
        word = entry["word"]
        filename = f"{clean_filename(word)}_{idx}.mp3"
        dest = AUDIO_DIR / filename

        # Skip if already exists
        if dest.exists():
            print(f"[{idx}/{len(entries)}] Exists: {filename}")
            skipped += 1
            continue

        print(f"[{idx}/{len(entries)}] Generating: {word}")
        try:
            tts = gTTS(text=word, lang=LANG, tld=TLD, slow=False)
            tts.save(str(dest))
            generated += 1
            print(f"  ✓ Saved: {filename}")
        except Exception as e:
            errors += 1
            print(f"  ✗ Error: {e}")

        # Small delay to be nice to Google TTS
        time.sleep(0.2)

    print(f"\nDone. Generated: {generated}, Skipped: {skipped}, Errors: {errors}")

if __name__ == "__main__":
    main()