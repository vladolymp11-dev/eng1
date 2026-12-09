import json
import os
import time
import requests
from pathlib import Path

WORDS_FILE = "words.json"
IMAGES_DIR = Path("media/images")
ATTRIBUTION_FILE = "media/image_attribution.json"
COMMONS_API = "https://commons.wikimedia.org/w/api.php"
USER_AGENT = "Spotlight2AnkiBot/1.0 (personal educational use; contact: cline-bot)"

ALLOWED_LICENSES = {
    "CC0",
    "CC BY 1.0", "CC BY 2.0", "CC BY 3.0", "CC BY 4.0",
    "CC BY-SA 1.0", "CC BY-SA 2.0", "CC BY-SA 3.0", "CC BY-SA 4.0",
    "Public Domain",
    "PD",
}

SKIP_WORDS = {
    "and", "i", "me", "my", "you", "it", "in", "on", "at", "to", "for", "of", "the", "a", "an",
    "is", "am", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did",
    "can", "could", "will", "would", "shall", "should", "may", "might", "must",
    "this", "that", "these", "those", "here", "there",
    "what", "who", "where", "when", "why", "how",
    "yes", "no", "not", "but", "or", "so", "if", "then", "than", "as",
    "he", "she", "we", "they", "him", "her", "us", "them",
    "his", "her", "hers", "its", "our", "their", "my", "your",
    "let's", "let`s", "fine", "thanks", "hello", "goodbye", "go", "see", "look at",
    "how are you?", "what's your name?", "what`s your name?",
}


def clean_search_term(word: str) -> str:
    w = word.lower().strip()
    w = w.replace("`", "'").replace("’", "'")
    w = w.split("(")[0].strip()
    parts = w.split()
    return parts[0] if parts else w


def search_commons_image(query: str, max_retries: int = 3) -> dict | None:
    params = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrsearch": query,
        "gsrnamespace": 6,
        "gsrlimit": 5,
        "prop": "imageinfo",
        "iiprop": "url|extmetadata|mime|thumburl",
        "iiurlwidth": 400,
    }
    for attempt in range(max_retries):
        try:
            r = requests.get(COMMONS_API, params=params, headers={"User-Agent": USER_AGENT}, timeout=30)
            if r.status_code == 429:
                wait_time = 5 * (attempt + 1)
                print(f"  [Rate limited] Waiting {wait_time}s before retry...")
                time.sleep(wait_time)
                continue
            if r.status_code != 200:
                return None
            data = r.json()
            pages = data.get("query", {}).get("pages", {})
            for pid, page in pages.items():
                ii = page.get("imageinfo", [{}])[0]
                extmeta = ii.get("extmetadata", {})
                license_short = extmeta.get("LicenseShortName", {}).get("value", "")
                license_url = extmeta.get("LicenseUrl", {}).get("value", "")
                artist = extmeta.get("Artist", {}).get("value", "Unknown")
                credit = extmeta.get("Credit", {}).get("value", "")
                if license_short in ALLOWED_LICENSES:
                    thumb = ii.get("thumburl") or ii.get("url")
                    if thumb and thumb.lower().endswith((".jpg", ".jpeg", ".png", ".gif", ".webp")):
                        return {
                            "title": page.get("title", ""),
                            "url": thumb,
                            "license": license_short,
                            "license_url": license_url,
                            "artist": artist,
                            "credit": credit,
                            "mime": ii.get("mime", ""),
                        }
            return None
        except Exception as e:
            print(f"  [Commons error attempt {attempt+1}] {query}: {e}")
            if attempt < max_retries - 1:
                time.sleep(2)
    return None


def download_image(url: str, dest_path: Path, max_retries: int = 3) -> bool:
    for attempt in range(max_retries):
        try:
            r = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=30, stream=True)
            if r.status_code == 429:
                wait_time = 5 * (attempt + 1)
                print(f"  [Rate limited download] Waiting {wait_time}s...")
                time.sleep(wait_time)
                continue
            if r.status_code == 200:
                with open(dest_path, "wb") as f:
                    for chunk in r.iter_content(8192):
                        f.write(chunk)
                return True
        except Exception as e:
            print(f"  [Download error attempt {attempt+1}] {url}: {e}")
            if attempt < max_retries - 1:
                time.sleep(2)
    return False


def main():
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)

    with open(WORDS_FILE, encoding="utf-8") as f:
        entries = json.load(f)

    unique_search_terms = {}
    for e in entries:
        term = clean_search_term(e["word"])
        if term not in SKIP_WORDS and len(term) > 1:
            if term not in unique_search_terms:
                unique_search_terms[term] = e["word"]

    print(f"Unique search terms: {len(unique_search_terms)}")

    attribution = {}
    downloaded = 0

    for idx, (search_term, original_word) in enumerate(unique_search_terms.items(), 1):
        print(f"[{idx}/{len(unique_search_terms)}] Searching: '{search_term}' (from '{original_word}')")
        result = search_commons_image(search_term)
        if result:
            ext = ".jpg"
            if result["url"].lower().endswith(".png"):
                ext = ".png"
            elif result["url"].lower().endswith(".gif"):
                ext = ".gif"
            elif result["url"].lower().endswith(".webp"):
                ext = ".webp"

            safe_name = "".join(c for c in search_term if c.isalnum() or c in ("-", "_")).strip()
            filename = f"{safe_name}_{idx}{ext}"
            dest = IMAGES_DIR / filename

            if download_image(result["url"], dest):
                attribution[filename] = {
                    "search_term": search_term,
                    "original_word": original_word,
                    "commons_title": result["title"],
                    "license": result["license"],
                    "license_url": result["license_url"],
                    "artist": result["artist"],
                    "credit": result["credit"],
                    "source_url": result["url"],
                }
                downloaded += 1
                print(f"  ✓ Saved as {filename} ({result['license']})")
            else:
                print(f"  ✗ Download failed")
        else:
            print(f"  — No suitable image found")

        time.sleep(2.0)

    with open(ATTRIBUTION_FILE, "w", encoding="utf-8") as f:
        json.dump(attribution, f, ensure_ascii=False, indent=2)

    print(f"\nDone. Downloaded {downloaded} images. Attribution saved to {ATTRIBUTION_FILE}")


if __name__ == "__main__":
    main()