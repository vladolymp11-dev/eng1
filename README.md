# English learning cards — Spotlight 2–8

This repository contains the source data, scripts, images, and audio used to build the English vocabulary cards for Spotlight classes 2–8.

## Download ready-to-use Anki decks

The generated deck packages are published as GitHub Release assets rather than stored in the repository root. This keeps the source tree lighter while preserving direct downloads.

**[Download all Spotlight class decks (2–8)](https://github.com/brumbumsik5-source/eng/releases/tag/spotlight-class-decks-2026-12-08)**

Available files:
- [Spotlight_2_Class.apkg](https://github.com/brumbumsik5-source/eng/releases/download/spotlight-class-decks-2026-12-08/Spotlight_2_Class.apkg)
- [Spotlight_3_Class.apkg](https://github.com/brumbumsik5-source/eng/releases/download/spotlight-class-decks-2026-12-08/Spotlight_3_Class.apkg)
- [Spotlight_4_Class.apkg](https://github.com/brumbumsik5-source/eng/releases/download/spotlight-class-decks-2026-12-08/Spotlight_4_Class.apkg)
- [Spotlight_5_Class.apkg](https://github.com/brumbumsik5-source/eng/releases/download/spotlight-class-decks-2026-12-08/Spotlight_5_Class.apkg)
- [Spotlight_6_Class.apkg](https://github.com/brumbumsik5-source/eng/releases/download/spotlight-class-decks-2026-12-08/Spotlight_6_Class.apkg)
- [Spotlight_7_Class.apkg](https://github.com/brumbumsik5-source/eng/releases/download/spotlight-class-decks-2026-12-08/Spotlight_7_Class.apkg)
- [Spotlight_8_Class.apkg](https://github.com/brumbumsik5-source/eng/releases/download/spotlight-class-decks-2026-12-08/Spotlight_8_Class.apkg)

## Repository contents

- `words_class*.json` — vocabulary data by class
- `media/` — card images and audio
- Python scripts — source scraping, media preparation, deck generation, and validation
- `.github/workflows/` — repository validation, manual photo refresh, and manual Anki deck builds

To rebuild or update a deck, use the corresponding source data and generation scripts. Releases are snapshots; source materials remain the canonical editable inputs.


## Replace pictograms with real photographs

The photo-only downloader searches Wikimedia Commons for real photographs and
does not create emoji or locally drawn pictogram fallbacks. Existing verified
photographs are kept; words without a sufficiently relevant photograph are
written to `media/classN/photo_review_queue.json` for manual review.

Run one class at a time to avoid excessive API traffic:

```bash
python download_real_photo_batch.py --class 2
python download_real_photo_batch.py --class 3
python download_real_photo_batch.py --class 4
python download_real_photo_batch.py --class 5
python download_real_photo_batch.py --class 6
python download_real_photo_batch.py --class 7
python download_real_photo_batch.py --class 8
```

A class deck should only be rebuilt after its photo review queue has been reviewed and the images have been visually checked for meaning. The queue is a deliberate quality-control step: a missing photograph is preferable to a misleading image.

## GitHub Actions

- **Validate vocabulary repository** runs on pushes and pull requests.
- **Refresh real vocabulary photos** is started manually from Actions and processes one selected class, committing the updated images and review queue to the selected branch.
- **Build Anki deck** is started manually and uploads the selected class deck as a workflow artifact.

Generated `.apkg` packages and Python caches are not stored in the source tree.


Photo refresh and deck build workflows are maintained on the `feature/real-photo-cards` branch until the complete photo review is approved.


## Current card-quality audit

The existing image folders are not yet photo-complete. A repository audit found extensive pictogram fallbacks and missing local image files, especially in classes 5, 7, and 8. Class 6's vocabulary JSON is also an exact duplicate of class 3 and must be reconstructed from the class 6 source before release.

See [CARD_PHOTO_AUDIT.md](CARD_PHOTO_AUDIT.md) for measured counts and the repair plan. Run `python audit_card_quality.py` to check vocabulary-to-attribution coverage and missing files; use `--strict-photo` to require photo-only records. A metadata label alone does not establish that a photograph matches the intended word: candidates still require visual review.

Repairs are being prepared on `work/card-photo-quality`. The `main` branch remains unchanged while the source vocabulary and photographs are audited.
