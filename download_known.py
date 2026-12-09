import json
import requests
import time
import os
from pathlib import Path

WORDS_FILE = "words.json"
IMAGES_DIR = Path("media/images")
ATTRIBUTION_FILE = "media/image_attribution.json"
KNOWN_FILE = "known_images.json"
WIKIMEDIA_API = "https://commons.wikimedia.org/w/api.php"
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

def clean(w):
    w = w.lower().strip().replace("`", "'").replace("\u2019", "'").split("(")[0].strip()
    return " ".join(w.split()[:2])

def get_file_info(filename):
    """Get file info from Wikimedia Commons for a known file."""
    params = {
        "action": "query",
        "format": "json",
        "titles": f"File:{filename}",
        "prop": "imageinfo",
        "iiprop": "url|extmetadata|thumburl",
        "iiurlwidth": 800,
    }
    r = requests.get(WIKIMEDIA_API, params=params, headers={"User-Agent": USER_AGENT}, timeout=30)
    if r.status_code != 200:
        return None
    pages = r.json().get("query", {}).get("pages", {})
    for pid, page in pages.items():
        if pid == "-1":
            return None
        ii = page.get("imageinfo", [{}])[0]
        ext = ii.get("extmetadata", {})
        lic = ext.get("LicenseShortName", {}).get("value", "").lower()
        if lic in {"cc0", "cc-by", "cc-by-sa", "pd", "public domain"}:
            thumb = ii.get("thumburl") or ii.get("url")
            if thumb:
                return {
                    "url": thumb,
                    "title": page.get("title", ""),
                    "creator": ext.get("Artist", {}).get("value", "Unknown"),
                    "license": lic,
                    "attribution": ext.get("Credit", {}).get("value", ""),
                }
    return None

def download_image(url, dest_path):
    try:
        r = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=30)
        if r.status_code == 200:
            with open(dest_path, "wb") as f:
                f.write(r.content)
            return True
    except Exception as e:
        print(f"    Download error: {e}")
    return False

def main():
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)

    with open(WORDS_FILE, encoding="utf-8") as f:
        entries = json.load(f)

    with open(KNOWN_FILE, encoding="utf-8") as f:
        known = json.load(f)

    # Build word mapping
    word_map = {}
    for e in entries:
        w = e["word"].lower().strip().replace("`", "'").replace("\u2019", "'").split("(")[0].strip()
        if w and w not in word_map:
            word_map[w] = e["word"]

    if os.path.exists(ATTRIBUTION_FILE):
        with open(ATTRIBUTION_FILE, encoding="utf-8") as f:
            attr = json.load(f)
    else:
        attr = {}

    dl = 0
    for word, filename in known.items():
        if word not in word_map:
            continue
        orig = word_map[word]
        safe = word.replace(" ", "_")
        fn = f"{safe}.png"
        dest = IMAGES_DIR / fn

        if dest.exists() and dest.stat().st_size > 10000:
            print(f"{word} -> already exists")
            continue

        print(f"Downloading {word} from {filename}...")
        info = get_file_info(filename)
        if info:
            if download_image(info["url"], IMAGES_DIR / fn):
                attr[fn] = {
                    "word": orig, "search_term": word, "source": "wikimedia",
                    "title": info["title"], "creator": info["creator"],
                    "license": info["license"], "attribution": info["attribution"],
                    "source_url": info["url"]
                }
                dl += 1
                print(f"  OK ({info['license']})")
            else:
                print(f"  Download failed")
        else:
            print(f"  File not found or not CC-licensed")

        time.sleep(1)

    with open(ATTRIBUTION_FILE, "w", encoding="utf-8") as f:
        json.dump(attr, f, ensure_ascii=False, indent=2)
    print(f"Done: downloaded {dl} new images")

if __name__ == "__main__":
    main()