#!/usr/bin/env python3
"""Audit whether words_class6.json resembles the published Spotlight 6 syllabus.

This is a diagnostic only: it never rewrites vocabulary or media files.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# Representative vocabulary anchors from the 2023 Student's Book module map.
# They are coverage signals, not an exhaustive vocabulary list.
ANCHORS = {
    "Module 1 — Who's who?": {"nationality", "postcode", "cousin", "Chile"},
    "Module 2 — Here we are!": {"birthday", "armchair", "chemist's", "neighbourhood"},
    "Module 3 — Getting around": {"pedestrian", "traffic", "bicycle helmet", "underground"},
    "Module 4 — Day after day": {"dormitory", "daily routine", "often", "soap opera"},
    "Module 5 — Feasts": {"celebration", "pumpkin", "wreath", "festival"},
    "Module 6 — Leisure activities": {"backgammon", "billiards", "board game", "windsurfing"},
    "Module 7 — Now & then": {"ghost town", "yesterday", "biography", "cartoon"},
    "Module 8 — House Rules": {"accommodation", "cottage", "aquarium", "swimming pool"},
    "Module 9 — Food & Refreshments": {"celery", "mushroom", "poultry", "spaghetti"},
    "Module 10 — Holiday Time": {"rainy", "cloudy", "holiday activities", "sightseeing"},
}


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def terms(rows) -> set[str]:
    return {
        re.sub(r"\s+", " ", str(row.get("word", "")).strip()).casefold()
        for row in rows
        if isinstance(row, dict) and row.get("word")
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Return a failing exit code when a critical mismatch is detected",
    )
    args = parser.parse_args()

    class3 = load(ROOT / "words_class3.json")
    class6 = load(ROOT / "words_class6.json")
    words6 = terms(class6)
    errors: list[str] = []
    warnings: list[str] = []

    if class3 == class6:
        errors.append(
            "words_class6.json is structurally identical to words_class3.json"
        )

    if len(words6) < 150:
        errors.append(
            f"class 6 has only {len(words6)} distinct terms; unexpectedly small "
            "for the 10-module course"
        )

    for module, expected in ANCHORS.items():
        found = sorted(expected & words6)
        missing = sorted(expected - words6)
        print(f"{module}: {len(found)}/{len(expected)} representative anchors present")
        if not found:
            errors.append(f"{module}: none of its representative anchors are present")
        elif missing:
            warnings.append(f"{module}: missing anchors: {', '.join(missing)}")

    if errors:
        print("\nSPOTLIGHT 6 SOURCE AUDIT: FAILED")
        for item in errors:
            print("ERROR:", item)
    else:
        print("\nSPOTLIGHT 6 SOURCE AUDIT: no critical mismatch detected")
    for item in warnings:
        print("WARNING:", item)

    print("\nNo files were modified.")
    return 1 if errors and args.strict else 0


if __name__ == "__main__":
    sys.exit(main())
