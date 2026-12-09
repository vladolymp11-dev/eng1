#!/usr/bin/env python3
"""Audit Spotlight vocabulary-to-image coverage without downloading anything.

Run from the repository root:
    python audit_card_quality.py
    python audit_card_quality.py --strict-photo

The audit distinguishes real-photo metadata from pictogram fallbacks. It checks
that each vocabulary item has attribution and that every attributed image file
exists. It cannot determine visual-semantic correctness automatically; those
cases still need visual review.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GRADES = range(2, 9)
PHOTO_METHODS = {
    "wikimedia_commons_photo",
    "Wikimedia Commons",
    "Wikipedia REST API",
}


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    except Exception as exc:
        print(f"ERROR: cannot parse {path.relative_to(ROOT)}: {exc}")
        return None


def grade_paths(grade: int):
    words = ROOT / ("words.json" if grade == 2 else f"words_class{grade}.json")
    media = ROOT / "media" / (f"class{grade}" if grade > 2 else "")
    return words, media


def normalized_records(value):
    if isinstance(value, dict):
        return list(value.values())
    if isinstance(value, list):
        return value
    return []


def audit_grade(grade: int):
    word_path, media_root = grade_paths(grade)
    words = load_json(word_path)
    attrs = load_json(media_root / "image_attribution.json")
    if not isinstance(words, list):
        return {"grade": grade, "error": f"missing/invalid {word_path.name}"}
    if attrs is None:
        return {"grade": grade, "error": "missing image_attribution.json"}

    records = normalized_records(attrs)
    by_word = {}
    for item in records:
        if isinstance(item, dict) and item.get("word"):
            by_word.setdefault(str(item["word"]).strip().casefold(), []).append(item)

    vocabulary = {
        str(item.get("word", "")).strip().casefold()
        for item in words
        if isinstance(item, dict) and item.get("word")
    }
    missing_attribution = sorted(vocabulary - set(by_word))
    extra_attribution = sorted(set(by_word) - vocabulary)

    methods = Counter()
    missing_files = []
    non_photo_words = []
    for item in records:
        method = str(item.get("method") or item.get("source") or "unspecified")
        methods[method] += 1
        filename = item.get("filename")
        if filename and not (media_root / "images" / str(filename)).is_file():
            missing_files.append({"word": item.get("word"), "filename": filename})
        if method not in PHOTO_METHODS:
            non_photo_words.append(str(item.get("word", "")))

    image_dir = media_root / "images"
    image_files = (
        sum(1 for p in image_dir.iterdir() if p.is_file())
        if image_dir.is_dir()
        else 0
    )
    photo_count = sum(methods[m] for m in PHOTO_METHODS)
    return {
        "grade": grade,
        "vocabulary_items": len(words),
        "unique_terms": len(vocabulary),
        "attribution_records": len(records),
        "image_files": image_files,
        "photo_records": photo_count,
        "non_photo_records": len(non_photo_words),
        "missing_attribution": missing_attribution,
        "extra_attribution": extra_attribution,
        "missing_image_files": missing_files,
        "methods": dict(methods),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--strict-photo",
        action="store_true",
        help="Exit non-zero when any term lacks a real-photo record or image file.",
    )
    args = parser.parse_args()

    reports = [audit_grade(grade) for grade in GRADES]
    print("SPOTLIGHT CARD QUALITY AUDIT")
    print("============================")
    failures = 0
    for report in reports:
        if "error" in report:
            print(f"Class {report['grade']}: ERROR — {report['error']}")
            failures += 1
            continue
        grade = report["grade"]
        print(
            f"Class {grade}: {report['vocabulary_items']} words | "
            f"{report['image_files']} image files | "
            f"{report['photo_records']} photo records | "
            f"{report['non_photo_records']} non-photo records"
        )
        if report["missing_attribution"]:
            print(f"  Missing attribution ({len(report['missing_attribution'])}): "
                  + ", ".join(report["missing_attribution"][:12]))
        if report["missing_image_files"]:
            print(f"  Missing files ({len(report['missing_image_files'])}): "
                  + ", ".join(x['word'] for x in report["missing_image_files"][:12]))
        if report["extra_attribution"]:
            print(f"  Attribution not in vocabulary ({len(report['extra_attribution'])}): "
                  + ", ".join(report["extra_attribution"][:12]))
        if args.strict_photo and (
            report["missing_attribution"]
            or report["missing_image_files"]
            or report["non_photo_records"]
        ):
            failures += 1

    # Detect exact duplicate word-list payloads between different grades.
    hashes = {}
    for grade in GRADES:
        path, _ = grade_paths(grade)
        payload = load_json(path)
        if payload is None:
            continue
        digest = hashlib.sha256(
            json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
        ).hexdigest()
        if digest in hashes:
            print(
                f"WARNING: class {grade} vocabulary is byte-content-equivalent "
                f"to class {hashes[digest]} ({path.name})"
            )
        else:
            hashes[digest] = grade

    if failures:
        print(f"\nAUDIT FAILED: {failures} blocking issue(s).")
        return 1
    print("\nAudit complete. Visual relevance still requires human review.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
