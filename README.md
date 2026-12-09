# English learning cards — Spotlight 2–8

This repository contains source vocabulary, media, scripts, and workflows for English-learning cards based on Spotlight classes 2–8.

## Download Anki decks

Generated decks are published as release assets:
[Spotlight class decks 2–8](https://github.com/brumbumsik5-source/eng/releases/tag/spotlight-class-decks-2026-12-08).

## Repository contents

- `words_class*.json` — vocabulary by class
- `media/` — card images, audio, and attribution metadata
- Python scripts — vocabulary import, media preparation, deck generation, and validation
- `.github/workflows/` — repository validation, manual photo refresh, and deck builds

## Photo quality

The photo-only downloader searches for real photographs and does not create emoji or locally drawn pictogram fallbacks. Existing media should be preserved until relevant replacement photographs are verified. Unresolved words belong in the class photo review queue; a missing photograph is preferable to a misleading one.

Refreshes are serialized globally to avoid concurrent Git pushes. Run photo refreshes only after the vocabulary source for that class has been verified, then visually review the candidates before rebuilding the deck.

## Spotlight 6 data status

**Class 6 vocabulary is not yet verified.** The current `words_class6.json` duplicates class 3 and contains unit labels/terms inconsistent with the ten-module Spotlight 6 syllabus. The corrected scraper target (`grk=16`) is guarded against obvious wrong-course responses, but the upstream source could not be independently retrieved during the latest audit.

See [SPOTLIGHT6_SOURCE_AUDIT.md](SPOTLIGHT6_SOURCE_AUDIT.md) and run:

```bash
python audit_spotlight6_source.py
```

This diagnostic does not modify vocabulary. Do not rebuild or refresh class 6 cards from the current file until an authorized, verifiable class 6 vocabulary export has been obtained and reconciled.

## Quality audit

See [CARD_PHOTO_AUDIT.md](CARD_PHOTO_AUDIT.md) for the image baseline and repair plan. Run `python audit_card_quality.py` to inspect vocabulary-to-attribution coverage and missing files. A source label alone does not establish that an image is semantically correct; photographs still require visual review.
