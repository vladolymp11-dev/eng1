#!/usr/bin/env python3
"""Replace pictogram fallbacks with real Wikimedia Commons photographs.

Run one class at a time:
    python download_real_photo_batch.py --class 3
    python download_real_photo_batch.py --class 8

The pipeline keeps existing verified photographs, searches Commons for all
other terms, and writes unresolved terms to media/classN/photo_review_queue.json.
It never creates a pictogram when no suitable photograph is found.
"""
from __future__ import annotations

import argparse
import os
from importlib import import_module


MODULES = {
    2: "download_real_photos_v3",
    3: "download_spotlight3_images",
    4: "download_spotlight4_images",
    5: "download_spotlight5_images",
    6: "download_spotlight6_images",
    7: "download_spotlight7_images",
    8: "download_spotlight8_images",
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--class", dest="grade", type=int, choices=MODULES, required=True)
    args = parser.parse_args()

    os.environ["SPOTLIGHT_PHOTO_ONLY"] = "1"
    module = import_module(MODULES[args.grade])

    # The grade 4 downloader is the shared engine for grades 4–8.
    if args.grade == 2:
        module.PHOTO_ONLY = True
    else:
        engine = module if args.grade in (3, 4) else import_module("download_spotlight4_images")
        engine.PHOTO_ONLY = True
        if hasattr(engine, "PREFER_PICTOGRAM"):
            engine.PREFER_PICTOGRAM.clear()
        if hasattr(engine, "MAX_COMMONS_SEARCHES"):
            engine.MAX_COMMONS_SEARCHES = None

    print(f"Starting photo-only image refresh for Spotlight class {args.grade}")
    module.main()


if __name__ == "__main__":
    main()
