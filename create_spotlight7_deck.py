import html
import json

import genanki

import create_spotlight6_deck as previous_deck
from spotlight7_common import (
    AUDIO_DIR,
    ATTRIBUTION_FILE,
    IMAGES_DIR,
    OUTPUT_APKG,
    audio_filename,
    image_filename,
    load_words,
    unique_words,
)


DECK_ID = 2059400710
REVERSE_DECK_ID = 2059400711
MODEL_ID = 1607392731
REVERSE_MODEL_ID = 1607392732

MODEL = genanki.Model(
    MODEL_ID,
    "Spotlight7 Basic",
    fields=[
        {"name": "Word"},
        {"name": "Transcription"},
        {"name": "Translation"},
        {"name": "Audio"},
        {"name": "Image"},
        {"name": "ImageCredit"},
        {"name": "Unit"},
    ],
    templates=[
        {
            "name": "English -> Russian",
            "qfmt": """
<div class="word">{{Word}}</div>
{{#Transcription}}<div class="transcription">{{Transcription}}</div>{{/Transcription}}
<div class="audio-btn">{{Audio}}</div>
<div class="unit-tag">{{Unit}}</div>
""",
            "afmt": """
{{FrontSide}}
<hr>
<div class="translation">{{Translation}}</div>
{{Image}}
{{ImageCredit}}
""",
        }
    ],
    css=previous_deck.previous_deck.CSS,
)

REVERSE_MODEL = genanki.Model(
    REVERSE_MODEL_ID,
    "Spotlight7 Reverse",
    fields=[
        {"name": "Word"},
        {"name": "Transcription"},
        {"name": "Translation"},
        {"name": "Audio"},
        {"name": "Image"},
        {"name": "Unit"},
        {"name": "ImageCredit"},
        {"name": "ThematicTags"},
    ],
    templates=[
        {
            "name": "Russian -> English",
            "qfmt": """
<div class="translation">{{Translation}}</div>
<div class="unit-tag">{{Unit}}</div>
""",
            "afmt": """
{{FrontSide}}
<hr>
<div class="word">{{Word}}</div>
{{#Transcription}}<div class="transcription">{{Transcription}}</div>{{/Transcription}}
{{Image}}
{{ImageCredit}}
<div class="thematic-tag">{{ThematicTags}}</div>
<div class="audio-btn">{{Audio}}</div>
""",
        }
    ],
    css=previous_deck.previous_deck.CSS,
)


def main() -> None:
    entries = load_words()
    words = unique_words(entries)
    if not ATTRIBUTION_FILE.is_file():
        raise FileNotFoundError(f"Missing image attribution data: {ATTRIBUTION_FILE}")
    attribution_data = json.loads(ATTRIBUTION_FILE.read_text(encoding="utf-8"))
    attributions = {
        str(record["word"]).casefold(): record for record in attribution_data
    }

    deck = genanki.Deck(DECK_ID, "Spotlight 7 Class (English -> Russian)")
    reverse_deck = genanki.Deck(
        REVERSE_DECK_ID, "Spotlight 7 Class (Russian -> English)"
    )
    media_files: set[str] = set()

    for entry in entries:
        word = str(entry["word"]).strip()
        transcription = str(entry["transcription"]).strip()
        translation = str(entry["translation"]).strip()
        unit = str(entry["unit"]).strip()
        unit_index = int(entry["unit_index"])
        if not word or not translation:
            raise ValueError(f"Incomplete vocabulary entry: {entry!r}")

        audio_path = AUDIO_DIR / audio_filename(word)
        image_path = IMAGES_DIR / image_filename(word)
        if not audio_path.is_file():
            raise FileNotFoundError(f"Missing audio for {word!r}: {audio_path}")
        if not image_path.is_file():
            raise FileNotFoundError(f"Missing image for {word!r}: {image_path}")
        attribution = attributions.get(word.casefold())
        if attribution is None:
            raise ValueError(f"Missing image attribution for {word!r}")
        media_files.update((str(audio_path), str(image_path)))

        audio_field = f"[sound:{audio_filename(word)}]"
        image_field = f'<img src="{image_filename(word)}">'
        unit_tag = f"spotlight7_unit{unit_index:02d}_{previous_deck.previous_deck.sanitize_tag(unit)}"
        common_tags = [unit_tag, "spotlight7", "grade7"]

        deck.add_note(
            genanki.Note(
                model=MODEL,
                fields=[
                    html.escape(word),
                    html.escape(transcription),
                    html.escape(translation),
                    audio_field,
                    image_field,
                    previous_deck.previous_deck.image_credit_markup(attribution),
                    html.escape(unit),
                ],
                tags=common_tags,
                guid=genanki.guid_for("spotlight7", word, str(unit_index)),
            )
        )
        reverse_deck.add_note(
            genanki.Note(
                model=REVERSE_MODEL,
                fields=[
                    html.escape(word),
                    html.escape(transcription),
                    html.escape(translation),
                    audio_field,
                    image_field,
                    html.escape(unit),
                    previous_deck.previous_deck.image_credit_markup(attribution),
                    "general",
                ],
                tags=[*common_tags, "reverse"],
                guid=genanki.guid_for("spotlight7", word, "reverse", str(unit_index)),
            )
        )

    package = genanki.Package([deck, reverse_deck])
    package.media_files = sorted(media_files)
    package.write_to_file(str(OUTPUT_APKG))
    print(
        f"Created {OUTPUT_APKG.name}: {len(entries)} entries, "
        f"{len(words)} unique words, {len(media_files)} media files."
    )


if __name__ == "__main__":
    main()
