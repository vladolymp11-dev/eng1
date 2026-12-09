import argparse
import json
import re
from pathlib import Path
from urllib.parse import parse_qs, urljoin, urlparse

import requests
from bs4 import BeautifulSoup


BASE_URL = "https://учитесь.рф/"
# Confirmed in the site's catalogue: grk=2 is Grade 6 Spotlight 6.
PROGRAM_URL = urljoin(BASE_URL, "programma.php?grk=2")
DEFAULT_OUTPUT = Path(__file__).with_name("words_class6_source_candidate.json")
# These are the actual section names on the Grade 6 programme page.
EXPECTED_UNIT_MARKERS = (
    "family members",
    "happy times",
    "road safety",
    "holiday plans",
)
# Exact page sequence observed on the confirmed Grade 6 programme page.
# Includes 50 module/reading sections and three explicitly labelled exercises.
EXPECTED_PGK_ORDER = [
    40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 8, 51, 52, 53,
    54, 55, 5, 56, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18,
    19, 20, 21, 22, 23, 24, 25, 264, 26, 265, 27, 28, 29, 30, 31,
    32, 33, 34, 35, 36, 37, 38,
]


def clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def get_soup(session: requests.Session, url: str) -> BeautifulSoup:
    response = session.get(url, timeout=30)
    response.raise_for_status()
    response.encoding = "windows-1251"
    return BeautifulSoup(response.text, "html.parser")


def main() -> None:
    parser = argparse.ArgumentParser(description="Scrape the Spotlight 6 source vocabulary.")
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Candidate JSON output path (never overwrites words_class6.json by default).",
    )
    args = parser.parse_args()

    with requests.Session() as session:
        session.headers.update(
            {"User-Agent": "Spotlight6AnkiVocabulary/1.0 (educational use)"}
        )
        program = get_soup(session, PROGRAM_URL)
        units = [
            (clean_text(link.get_text()), urljoin(BASE_URL, link["href"]))
            for link in program.find_all("a", href=True)
            if "slova.php?pgk=" in link["href"]
        ]
        if not units:
            raise RuntimeError(f"No unit links found at {PROGRAM_URL}")

        actual_pgtk_order = [
            int(parse_qs(urlparse(unit_url).query).get("pgk", ["-1"])[0])
            for _, unit_url in units
        ]
        if actual_pgtk_order != EXPECTED_PGK_ORDER:
            raise RuntimeError(
                "Spotlight 6 source link structure changed; "
                f"expected pgk sequence {EXPECTED_PGK_ORDER}, got {actual_pgtk_order}"
            )

        unit_titles = " | ".join(name.casefold() for name, _ in units)
        missing_markers = [
            marker for marker in EXPECTED_UNIT_MARKERS if marker not in unit_titles
        ]
        if missing_markers:
            raise RuntimeError(
                f"{PROGRAM_URL} does not look like Spotlight 6; "
                f"missing expected module titles: {missing_markers}"
            )

        entries = []
        for unit_index, (unit_name, unit_url) in enumerate(units, start=1):
            soup = get_soup(session, unit_url)
            count = 0
            for row in soup.find_all("tr"):
                cells = row.find_all("td", class_="line", recursive=False)
                if len(cells) != 5:
                    continue
                word = clean_text(cells[1].get_text())
                if not word:
                    continue
                entries.append(
                    {
                        "unit_index": unit_index,
                        "unit": unit_name,
                        "word": word,
                        "transcription": clean_text(cells[3].get_text()),
                        "translation": clean_text(cells[4].get_text()),
                    }
                )
                count += 1
            print(f"[{unit_index:02d}/{len(units)}] {unit_name}: {count} words")

    if not entries:
        raise RuntimeError(f"No vocabulary entries found at {PROGRAM_URL}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(entries, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Saved {len(entries)} entries to {args.output}")


if __name__ == "__main__":
    main()
