#!/usr/bin/env python3
"""Fast, offline validation for Spotlight vocabulary sources and media metadata."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ERRORS: list[str] = []
WARNINGS: list[str] = []


def read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        ERRORS.append(f"{path.relative_to(ROOT)}: invalid JSON: {exc}")
        return None


def validate_grade(grade: int, allow_photo_queue: bool = False, require_photos: bool = False) -> None:
    word_path = ROOT / ("words.json" if grade == 2 else f"words_class{grade}.json")
    words = read_json(word_path)
    if not isinstance(words, list):
        ERRORS.append(f"{word_path.name}: expected a JSON list")
        return

    seen: set[tuple[int, str]] = set()
    for index, entry in enumerate(words, 1):
        for key in ("unit_index", "unit", "word", "translation"):
            if key not in entry or entry[key] in (None, ""):
                ERRORS.append(f"{word_path.name}:{index}: missing {key}")
        word = str(entry.get("word", "")).strip()
        unit_index = int(entry.get("unit_index", 0) or 0)
        if word:
            key = (unit_index, word.casefold())
            if key in seen:
                WARNINGS.append(f"{word_path.name}: repeated term in same unit: {word}")
            seen.add(key)

    media_root = ROOT / "media" / (f"class{grade}" if grade > 2 else "")
    attr_path = media_root / "image_attribution.json"
    attrs = read_json(attr_path)
    if attrs is None:
        return
    if grade == 2 and isinstance(attrs, dict):
        records = attrs
        queue_path = ROOT / "media" / "photo_review_queue.json"
        queue = read_json(queue_path) if allow_photo_queue and queue_path.is_file() else []
        queued_words = {str(item.get("word", "")).casefold() for item in queue or []}
        attributed_words = {str(record.get("word", "")).casefold() for record in records.values()}
        source_words = {str(item.get("word", "")).casefold() for item in words if item.get("word")}
        missing_words = sorted(source_words - attributed_words - (queued_words if allow_photo_queue else set()))
        if missing_words:
            ERRORS.append("class 2: " + str(len(missing_words)) + " words lack image attribution (e.g. " + ", ".join(missing_words[:8]) + ")")
        for filename, record in records.items():
            if not (media_root / "images" / filename).is_file():
                if not (allow_photo_queue and str(record.get("word", "")).casefold() in queued_words):
                    ERRORS.append(f"class 2 attribution references missing image: {filename}")
            source = str(record.get("source", ""))
            is_photo = source in {"Wikimedia Commons", "Wikipedia REST API"}
            if not is_photo:
                message = f"class 2: non-photo image remains for {record.get('word')!r}"
                (ERRORS if require_photos else WARNINGS).append(message)
        return
    if not isinstance(attrs, list):
        ERRORS.append(f"{attr_path.relative_to(ROOT)}: expected a JSON list")
        return

    queue_path = (ROOT / "media" / "photo_review_queue.json") if grade == 2 else (media_root / "photo_review_queue.json")
    queue = read_json(queue_path) if allow_photo_queue and queue_path.is_file() else []
    queued_words = {str(item.get("word", "")).casefold() for item in queue or []}
    by_word = {str(item.get("word", "")).casefold(): item for item in attrs}
    unique_words = {str(item.get("word", "")).casefold() for item in words if item.get("word")}
    missing = sorted(unique_words - set(by_word) - (queued_words if allow_photo_queue else set()))
    if missing:
        ERRORS.append(f"class {grade}: {len(missing)} words lack image attribution (e.g. {', '.join(missing[:8])})")
    for item in attrs:
        filename = str(item.get("filename") or "")
        if not filename:
            ERRORS.append(f"class {grade}: attribution entry has no filename: {item.get('word')}")
            continue
        if not (media_root / "images" / filename).is_file():
            if not (allow_photo_queue and str(item.get("word", "")).casefold() in queued_words):
                ERRORS.append(f"class {grade}: image file missing: {filename}")
        if item.get("method") in {"twemoji_pictogram", "local_pictogram", "reused_class2_image"}:
            message = f"class {grade}: non-photo image remains for {item.get('word')!r}"
            (ERRORS if require_photos else WARNINGS).append(message)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allow-photo-queue", action="store_true", help="Allow words awaiting photographs when listed in the review queue")
    parser.add_argument("--require-photos", action="store_true", help="Fail if any image is a pictogram rather than a photograph")
    args = parser.parse_args()
    for grade in range(2, 9):
        validate_grade(grade, allow_photo_queue=args.allow_photo_queue, require_photos=args.require_photos)
    if ERRORS:
        print("VALIDATION FAILED")
        for item in ERRORS:
            print("ERROR:", item)
    if WARNINGS:
        print(f"\nWarnings: {len(WARNINGS)}")
        for item in WARNINGS[:100]:
            print("WARNING:", item)
        if len(WARNINGS) > 100:
            print(f"... and {len(WARNINGS) - 100} more")
    if not ERRORS:
        print("Validation passed: vocabulary JSON and referenced media files are consistent.")
    return 1 if ERRORS else 0


if __name__ == "__main__":
    sys.exit(main())
