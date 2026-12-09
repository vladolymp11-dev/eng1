import json
import requests
import time
import os
from pathlib import Path

WORDS_FILE = "words.json"
IMAGES_DIR = Path("media/images")
ATTRIBUTION_FILE = "media/image_attribution.json"

OPENVERSE_API = "https://api.openverse.org/v1/images/"
WIKIMEDIA_API = "https://commons.wikimedia.org/w/api.php"

USER_AGENT = "Spotlight2AnkiBot/1.0 (personal educational use; contact: cline-bot)"

ALLOWED_LICENSES = {
    "cc0", "cc-by", "cc-by-sa", "pd", "public domain"
}

def clean_search_term(word: str) -> str:
    w = word.lower().strip().replace("`", "'").replace("’", "'")
    w = w.split("(")[0].strip()
    parts = w.split()
    return " ".join(parts[:3])

def search_openverse(query: str, max_results: int = 5) -> list:
    try:
        params = {
            "q": query,
            "license": "cc0,cc-by,cc-by-sa",
            "page_size": max_results,
            "format": "json"
        }
        r = requests.get(OPENVERSE_API, params=params, headers={"User-Agent": USER_AGENT}, timeout=30)
        if r.status_code != 200:
            return []
        data = r.json()
        results = data.get("results", [])
        filtered = []
        for item in results:
            license_type = item.get("license", "").lower()
            if license_type in ALLOWED_LICENSES:
                filtered.append({
                    "url": item.get("url"),
                    "thumbnail": item.get("thumbnail"),
                    "title": item.get("title", ""),
                    "creator": item.get("creator", ""),
                    "license": item.get("license", ""),
                    "license_version": item.get("license_version", ""),
                    "source": "openverse",
                    "attribution": item.get("attribution", ""),
                })
        return filtered
    except Exception as e:
        print(f"  [Openverse error] {query}: {e}")
    return []

def search_wikimedia(query: str, max_results: int = 3) -> list:
    try:
        params = {
            "action": "query",
            "format": "json",
            "generator": "search",
            "gsrsearch": query,
            "gsrnamespace": 6,
            "gsrlimit": max_results,
            "prop": "imageinfo",
            "iiprop": "url|extmetadata|mime|thumburl",
            "iiurlwidth": 600,
        }
        r = requests.get(WIKIMEDIA_API, params=params, headers={"User-Agent": USER_AGENT}, timeout=30)
        if r.status_code != 200:
            return []
        data = r.json()
        pages = data.get("query", {}).get("pages", {})
        results = []
        for pid, page in pages.items():
            ii = page.get("imageinfo", [{}])[0]
            extmeta = ii.get("extmetadata", {})
            license_short = extmeta.get("LicenseShortName", {}).get("value", "").lower()
            if license_short in ALLOWED_LICENSES:
                thumb = ii.get("thumburl") or ii.get("url")
                if thumb and thumb.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                    results.append({
                        "url": thumb,
                        "thumbnail": thumb,
                        "title": page.get("title", ""),
                        "creator": extmeta.get("Artist", {}).get("value", "Unknown"),
                        "license": license_short,
                        "license_version": "",
                        "source": "wikimedia",
                        "attribution": extmeta.get("Credit", {}).get("value", ""),
                    })
        return results
    except Exception as e:
        print(f"  [Wikimedia error] {query}: {e}")
    return []

def download_image(url: str, dest_path: Path, max_retries: int = 3) -> bool:
    for attempt in range(max_retries):
        try:
            r = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=30, stream=True)
            if r.status_code == 429:
                wait = 10 * (attempt + 1)
                print(f"    [Rate limited] Waiting {wait}s...")
                time.sleep(wait)
                continue
            if r.status_code == 200:
                with open(dest_path, "wb") as f:
                    for chunk in r.iter_content(8192):
                        f.write(chunk)
                return True
        except Exception as e:
            print(f"    [Download error attempt {attempt+1}] {url}: {e}")
            if attempt < max_retries - 1:
                time.sleep(2)
    return False

def main():
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)

    with open(WORDS_FILE, encoding="utf-8") as f:
        entries = json.load(f)

    unique_words = {}
    for idx, e in enumerate(entries):
        word = e["word"]
        clean = word.lower().strip().replace("`", "'").replace("’", "'").split("(")[0].strip()
        if clean and clean not in unique_words:
            unique_words[clean] = word

    print(f"Unique words to process: {len(unique_words)}")

    if os.path.exists(ATTRIBUTION_FILE):
        with open(ATTRIBUTION_FILE, encoding="utf-8") as f:
            attribution = json.load(f)
    else:
        attribution = {}

    downloaded = 0
    skipped = 0
    failed = []

    for idx, (search_term, original_word) in enumerate(unique_words.items(), 1):
        print(f"[{idx}/{len(unique_words)}] '{search_term}' (from '{original_word}')")

        safe_name = "".join(c for c in search_term if c.isalnum() or c in (" ", "-", "_")).strip()
        safe_name = safe_name.replace(" ", "_")
        filename = f"{safe_name}.png"
        dest = IMAGES_DIR / filename

        if dest.exists() and dest.stat().st_size > 5000:
            print(f"  -> Already has photo ({dest.stat().st_size} bytes), skipping")
            skipped += 1
            continue

        results = []

        print(f"  Searching Openverse...")
        results = search_openverse(search_term, max_results=3)

        if not results:
            print(f"  Searching Wikimedia Commons...")
            results = search_wikimedia(search_term, max_results=3)
            if results:
                time.sleep(4)

        if results:
            img_data = results[0]
            if download_image(img_data["url"], dest):
                attribution[filename] = {
                    "word": original_word,
                    "search_term": search_term,
                    "source": img_data["source"],
                    "title": img_data["title"],
                    "creator": img_data["creator"],
                    "license": img_data["license"],
                    "license_version": img_data.get("license_version", ""),
                    "attribution": img_data.get("attribution", ""),
                    "source_url": img_data["url"],
                }
                downloaded += 1
                print(f"  ✓ Downloaded ({img_data['source']}, {img_data['license']})")
            else:
                print(f"  ✗ Download failed")
                failed.append(search_term)
        else:
            print(f"  — No suitable image found")
            failed.append(search_term)

    with open(ATTRIBUTION_FILE, "w", encoding="utf-8") as f:
        json.dump(attribution, f, ensure_ascii=False, indent=2)

    print(f"\nDone. Downloaded: {downloaded}, Skipped: {skipped}, Failed: {len(failed)}")
    if failed:
        print(f"Failed words: {failed[:20]}...")
    print(f"Attribution saved to {ATTRIBUTION_FILE}")

if __name__ == "__main__":
    main()