# Card media audit — 2026-12-09

This report is based on the current `main` branch. It is a structural audit of the repository, not a claim that every image has been visually checked.

## Decision

Do **not** delete the repository or discard the vocabulary. The source contains useful textbook-aligned vocabulary, audio, image files, and per-card attribution metadata. Keep it as the recoverable baseline and do all repairs on `work/card-photo-quality`.

## Findings

| Class | Vocabulary rows | Image attribution records | Image files in class folder | Real-photo records | Non-photo / generated records | Attribution records with missing image file |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 227 | 225 | 225 | 69 | 156 | 0 |
| 3 | 355 | 354 | 354 | 111 | 243 | 0 |
| 4 | 340 | 338 | 338 | 58 | 280 | 0 |
| 5 | 1,383 | 1,300 | 1,000 | 2 | 1,298 | 300 |
| 6 | 355 | 354 | 354 | 1 | 353 | 0 |
| 7 | 1,227 | 1,169 | 1,000 | 6 | 1,163 | 169 |
| 8 | 2,289 | 2,083 | 1,000 | 2 | 2,081 | 1,083 |
| **Total** | **6,176** | **5,823** | **4,271** | **249** | **5,574** | **1,552** |

“Real-photo records” means the attribution metadata labels the source as Wikimedia Commons or Wikipedia REST API. This is not visual verification: some search matches can still be semantically wrong. “Non-photo” includes emoji/Twemoji, locally drawn pictograms, and generated number/flag cards.

### Critical defects

1. **Class 6 vocabulary is an exact duplicate of class 3.** `words_class6.json` and `words_class3.json` have the same Git blob SHA. However, class 6's image-attribution data contains a different word set (for example, `art`, `baby`, `cheese`, `armchair`). This is a source-data integrity error, not merely an image issue. Do not copy class 3 words into class 6 again; reconstruct class 6 from its own Spotlight 6 word list and reconcile against the supplied catalog.
2. **1,552 image files referenced by attribution are absent** in classes 5, 7, and 8: 300, 169, and 1,083 respectively. These cards cannot reliably render their intended local images.
3. **Only 249 of 5,823 image-attribution records are tagged as real photos.** The rest are primarily pictograms. Classes 5–8 are especially incomplete.
4. **Image relevance is not guaranteed by the existing downloader.** A Commons title/token score can select a technically real photograph that illustrates the wrong sense (e.g. abstract verbs, phrasal verbs, idioms, or homonyms). A successful download is not sufficient quality approval.
5. The class 2 attribution file contains entries that do not map one-to-one to the vocabulary rows. Reconciliation must use the word and unit context, not only filenames.

## Repair plan

1. Preserve all original JSON, audio, image assets, and metadata on `main`; use this branch for every repair.
2. Rebuild the canonical word lists for classes 2–8 from the provided Spotlight catalog, preserving unit/module order, spelling, transcription, and student-appropriate Russian meaning. Reconcile class 6 first because its JSON is demonstrably wrong.
3. Restore every missing image asset for classes 5, 7, and 8, but do not simply recreate missing files from questionable attribution URLs.
4. Replace pictograms with photographic images. Prefer a single clear, literal photograph for concrete nouns; use a clear real-world scene for actions, adjectives, phrases, and idioms.
5. Maintain an explicit review queue for words with ambiguous meanings or no suitable photograph. Never silently substitute an unrelated image or emoji.
6. Visually review each downloaded candidate against the exact vocabulary sense and the textbook unit. Store the source URL and a human-readable review status with each image.
7. Make deck builds fail when a card has no image, a non-photo fallback, a missing file, or an unreviewed candidate. Keep a separate permissive mode for development only.

## New audit command

Run from the repository root:

```bash
python audit_card_quality.py
python audit_card_quality.py --strict-photo
```

The audit script checks vocabulary/attribution coverage, missing local image files, non-photo methods, and exact duplicate vocabulary payloads. It cannot judge image meaning; human visual review remains mandatory.

## Scope note

The provided catalog URL is discoverable in search, and its index identifies Spotlight classes 2–8. Direct page retrieval from this environment is inconsistent, so the current report does not pretend that every source word has already been reconciled against every catalog page. The next data-repair pass must use the actual class/unit pages as the authority, not broad dictionary translations.
