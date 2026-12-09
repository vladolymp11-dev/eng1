import json
import re
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://учитесь.рф/"
PROG_URL = BASE_URL + "programma.php?grk=5"


def clean_text(s: str) -> str:
    s = re.sub(r"\s+", " ", s).strip()
    return s


def main():
    r = requests.get(PROG_URL, timeout=20)
    r.encoding = "windows-1251"
    soup = BeautifulSoup(r.text, "html.parser")

    units = []
    for a in soup.find_all("a", href=True):
        if "slova.php?pgk=" in a["href"]:
            units.append((clean_text(a.get_text()), a["href"]))

    all_entries = []
    for idx, (unit_name, href) in enumerate(units, start=1):
        ru = requests.get(BASE_URL + href, timeout=20)
        ru.encoding = "windows-1251"
        s = BeautifulSoup(ru.text, "html.parser")
        count = 0
        for tr in s.find_all("tr"):
            tds = tr.find_all("td", class_="line", recursive=False)
            if len(tds) == 5:
                word = clean_text(tds[1].get_text())
                transcription = clean_text(tds[3].get_text())
                # Keep clean translation text (remove excessive spaces, preserve readable meaning)
                translation = clean_text(tds[4].get_text())
                if word:
                    all_entries.append({
                        "unit_index": idx,
                        "unit": unit_name,
                        "word": word,
                        "transcription": transcription,
                        "translation": translation,
                    })
                    count += 1
        print(f"[{idx:02d}/{len(units)}] {unit_name}: {count} words")

    with open("words.json", "w", encoding="utf-8") as f:
        json.dump(all_entries, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(all_entries)} entries to words.json")


if __name__ == "__main__":
    main()
