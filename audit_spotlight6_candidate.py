#!/usr/bin/env python3
"""Audit a live Spotlight 6 candidate without changing repository vocabulary."""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path, help="Candidate JSON produced by the live scraper")
    args = parser.parse_args()
    entries = json.loads(args.candidate.read_text(encoding="utf-8"))
    if not isinstance(entries, list) or not entries:
        raise ValueError("Candidate must be a non-empty JSON list")

    errors: list[str] = []
    by_unit: dict[int, list[dict]] = defaultdict(list)
    by_word: dict[str, list[dict]] = defaultdict(list)
    missing_transcriptions = []

    for index, entry in enumerate(entries, 1):
        for field in ("unit_index", "unit", "word", "translation"):
            if not entry.get(field):
                errors.append(f"entry {index}: missing required {field}")
        if not entry.get("transcription"):
            missing_transcriptions.append(entry)
        by_unit[int(entry["unit_index"])].append(entry)
        by_word[str(entry["word"]).strip().casefold()].append(entry)

    duplicate_in_unit = []
    for unit_index, rows in by_unit.items():
        seen: set[str] = set()
        for row in rows:
            word = str(row["word"]).strip().casefold()
            if word in seen:
                duplicate_in_unit.append((unit_index, row["unit"], row["word"]))
            seen.add(word)

    if duplicate_in_unit:
        errors.append(f"{len(duplicate_in_unit)} duplicate word(s) within a single source section")

    unit_counts = {
        rows[0]["unit"]: len(rows)
        for _, rows in sorted(by_unit.items())
    }
    repeated_across_units = {
        word: rows for word, rows in by_word.items() if len({r["unit_index"] for r in rows}) > 1
    }

    print(f"TOTAL_ENTRIES={len(entries)}")
    print(f"UNIQUE_WORDS_CASEFOLDED={len(by_word)}")
    print(f"SOURCE_SECTIONS={len(by_unit)}")
    print(f"REPEATED_WORDS_ACROSS_SECTIONS={len(repeated_across_units)}")
    print(f"MISSING_TRANSCRIPTIONS={len(missing_transcriptions)}")
    print("MISSING_TRANSCRIPTION_SAMPLE=" + json.dumps(missing_transcriptions[:40], ensure_ascii=False))
    print("SECTION_COUNTS=" + json.dumps(unit_counts, ensure_ascii=False))

    if errors:
        print("SPOTLIGHT6_CANDIDATE_AUDIT=FAILED")
        for error in errors:
            print("ERROR:", error)
        return 1

    print("SPOTLIGHT6_CANDIDATE_AUDIT=PASSED")
    print("Note: missing transcriptions are reported, not treated as fatal; the deck template supports them.")
    print("Note: repeated words across different sections are preserved to retain unit context.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
