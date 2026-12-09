import json
import requests
import time
import os
from pathlib import Path

WORDS_FILE = "words.json"
IMAGES_DIR = Path("media/images")
ATTRIBUTION_FILE = "media/image_attribution.json"
WIKIMEDIA_API = "https://commons.wikimedia.org/w/api.php"
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
ALLOWED = {"cc0", "cc-by", "cc-by-sa", "pd", "public domain"}

PRIORITY = {
    "cat", "dog", "bird", "fish", "horse", "cow", "pig", "sheep", "chicken",
    "apple", "banana", "orange", "bread", "cake", "milk", "egg", "cheese",
    "bed", "chair", "table", "house", "home", "school", "book", "pen",
    "ball", "car", "bus", "train", "plane", "boat", "bike",
    "tree", "flower", "sun", "moon", "star", "cloud", "rain", "snow",
    "red", "blue", "green", "yellow", "black", "white", "brown", "pink",
    "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
    "mother", "father", "sister", "brother", "baby", "boy", "girl",
    "happy", "sad", "angry", "surprised",
    "run", "walk", "jump", "swim", "dance", "sing", "read", "write",
    "eat", "drink", "sleep", "cook", "play", "work",
    "shirt", "pants", "dress", "shoes", "hat", "coat",
    "beach", "park", "garden", "mountain", "river", "lake", "sea",
    "summer", "winter", "autumn", "spring",
}

SKIP = {
    "and", "i", "me", "my", "you", "it", "in", "on", "at", "to", "for", "of", "the", "a", "an",
    "is", "am", "are", "was", "were", "be", "been", "being", "have", "has", "had",
    "do", "does", "did", "can", "could", "will", "would", "should", "may", "might",
    "this", "that", "these", "those", "what", "who", "where", "when", "why", "how",
    "yes", "no", "not", "but", "or", "so", "if", "then", "than", "as", "he", "she",
    "we", "they", "him", "her", "us", "them", "his", "her", "hers", "its", "our",
    "their", "your", "let", "fine", "thanks", "hello", "goodbye", "go", "see"
}

def clean(w):
    w = w.lower().strip().replace("`", "'").replace("\u2019", "'").split("(")[0].strip()
    return " ".join(w.split()[:2])

def main():
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)

    with open(WORDS_FILE, encoding="utf-8") as f:
        entries = json.load(f)

    unique = {}
    for e in entries:
        c = clean(e["word"])
        if c and c not in unique:
            unique[c] = e["word"]

    sorted_words = sorted(unique.items(), key=lambda x: 0 if x[0] in PRIORITY else 1)
    print("Total:", len(sorted_words))

    if os.path.exists(ATTRIBUTION_FILE):
        with open(ATTRIBUTION_FILE, encoding="utf-8") as f:
            attr = json.load(f)
    else:
        attr = {}

    dl = sk = fl = 0
    for idx, (term, orig) in enumerate(sorted_words, 1):
        if term in SKIP:
            sk += 1
            continue
        print(f"[{idx}/{len(sorted_words)}] {term}")
        safe = "".join(c for c in term if c.isalnum() or c in " -_").strip().replace(" ", "_")
        fn = f"{safe}.png"
        dest = IMAGES_DIR / fn
        if dest.exists() and dest.stat().st_size > 10000:
            sk += 1
            continue
        time.sleep(3)
        params = {
            "action": "query", "format": "json", "generator": "search",
            "gsrsearch": term, "gsrnamespace": 6, "gsrlimit": 2,
            "prop": "imageinfo", "iiprop": "url|extmetadata|thumburl", "iiurlwidth": 800
        }
        r = requests.get(WIKIMEDIA_API, params=params, headers={"User-Agent": USER_AGENT}, timeout=30)
        if r.status_code == 429:
            print("  Rate limited, wait 30s")
            time.sleep(30)
            continue
        if r.status_code != 200:
            fl += 1
            continue
        pages = r.json().get("query", {}).get("pages", {})
        found = False
        for pid, p in pages.items():
            ii = p.get("imageinfo", [{}])[0]
            ext = ii.get("extmetadata", {})
            lic = ext.get("LicenseShortName", {}).get("value", "").lower()
            if lic in ALLOWED:
                thumb = ii.get("thumburl") or ii.get("url")
                if thumb and thumb.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                    r2 = requests.get(thumb, headers={"User-Agent": USER_AGENT}, timeout=30)
                    if r2.status_code == 200:
                        with open(dest, "wb") as f:
                            f.write(r2.content)
                        attr[fn] = {
                            "word": orig, "search_term": term, "source": "wikimedia",
                            "title": p.get("title"), "creator": ext.get("Artist", {}).get("value", ""),
                            "license": lic, "attribution": ext.get("Credit", {}).get("value", ""),
                            "source_url": thumb
                        }
                        dl += 1
                        found = True
                        print(f"  OK ({lic})")
                        break
        if not found:
            fl += 1
            print("  No image")
        if idx % 10 == 0:
            with open(ATTRIBUTION_FILE, "w", encoding="utf-8") as f:
                json.dump(attr, f, ensure_ascii=False, indent=2)

    with open(ATTRIBUTION_FILE, "w", encoding="utf-8") as f:
        json.dump(attr, f, ensure_ascii=False, indent=2)
    print(f"Done: downloaded={dl}, skipped={sk}, failed={fl}")

if __name__ == "__main__":
    main()