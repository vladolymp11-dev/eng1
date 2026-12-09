import html
import json

import genanki

from spotlight3_common import (
    AUDIO_DIR,
    ATTRIBUTION_FILE,
    IMAGES_DIR,
    OUTPUT_APKG,
    audio_filename,
    image_filename,
    load_words,
    unique_words,
)


DECK_ID = 2059400310
REVERSE_DECK_ID = 2059400311
MODEL_ID = 1607392331
REVERSE_MODEL_ID = 1607392332

CSS = """
.card {
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 22px;
    text-align: center;
    color: #2c3e50;
    background: linear-gradient(135deg, #fafafa 0%, #f0f4f8 100%);
    padding: 30px;
    line-height: 1.6;
}
.word { font-size: 36px; font-weight: 700; color: #1a5fb4; margin-bottom: 8px; }
.transcription { font-size: 20px; color: #555; font-style: italic; margin-bottom: 12px; }
.translation { font-size: 28px; font-weight: 600; color: #27ae60; margin-top: 15px; }
.unit-tag { font-size: 13px; color: #888; margin-top: 18px; padding: 4px 8px; background: #e8eef5; border-radius: 4px; display: inline-block; }
.thematic-tag { font-size: 11px; color: #666; margin-top: 10px; padding: 2px 6px; background: #f0f0f0; border-radius: 3px; display: inline-block; }
.image-credit { font-size: 10px; color: #777; margin-top: 8px; }
.image-credit a { color: #777; }
img { max-width: 100%; max-height: 300px; border-radius: 10px; margin-top: 15px; }
.audio-btn { margin-top: 10px; }
hr { border: none; border-top: 2px solid #e8eef5; margin: 20px 0; }
"""

MODEL = genanki.Model(
    MODEL_ID,
    "Spotlight3 Basic",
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
<div class="transcription">{{Transcription}}</div>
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
    css=CSS,
)

REVERSE_MODEL = genanki.Model(
    REVERSE_MODEL_ID,
    "Spotlight3 Reverse",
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
<div class="transcription">{{Transcription}}</div>
{{Image}}
{{ImageCredit}}
<div class="thematic-tag">{{ThematicTags}}</div>
<div class="audio-btn">{{Audio}}</div>
""",
        }
    ],
    css=CSS,
)


def sanitize_tag(value: str) -> str:
    tag = value.casefold()
    tag = "".join(character if character.isalnum() else "_" for character in tag)
    while "__" in tag:
        tag = tag.replace("__", "_")
    return tag.strip("_")[:50]


def image_credit_markup(record: dict[str, object]) -> str:
    method = str(record.get("method") or "")
    if method == "wikimedia_commons_photo":
        title = html.escape(str(record.get("title") or "Image"), quote=True)
        creator = html.escape(str(record.get("creator") or "Unknown creator"))
        landing_page = html.escape(
            str(record.get("landing_page") or record.get("url") or ""), quote=True
        )
        license_name = html.escape(str(record.get("license") or ""))
        license_url = html.escape(str(record.get("license_url") or ""), quote=True)
        title_markup = (
            f'<a href="{landing_page}">{title}</a>' if landing_page else title
        )
        license_markup = (
            f'<a href="{license_url}">{license_name}</a>'
            if license_url
            else license_name
        )
        return (
            f'<div class="image-credit">{title_markup} - {creator} - '
            f"{license_markup}</div>"
        )

    if method == "openverse_photo":
        title = html.escape(str(record.get("title") or "Image"), quote=True)
        creator = html.escape(str(record.get("creator") or "Unknown creator"))
        landing_page = html.escape(
            str(record.get("landing_page") or record.get("url") or ""), quote=True
        )
        license_code = str(record.get("license") or "")
        version = str(record.get("license_version") or "1.0")
        if license_code == "cc0":
            license_url = "https://creativecommons.org/publicdomain/zero/1.0/"
            license_name = "CC0"
        elif license_code == "pdm":
            license_url = "https://creativecommons.org/publicdomain/mark/1.0/"
            license_name = "Public Domain Mark"
        else:
            license_name = f"CC {license_code.upper()} {version}"
            license_url = (
                f"https://creativecommons.org/licenses/{license_code}/{version}/"
            )
        title_markup = (
            f'<a href="{landing_page}">{title}</a>' if landing_page else title
        )
        license_markup = (
            f'<a href="{html.escape(license_url, quote=True)}">'
            f"{html.escape(license_name)}</a>"
        )
        return (
            f'<div class="image-credit">{title_markup} - {creator} - '
            f"{license_markup}</div>"
        )

    source = str(record.get("source") or "")
    if method == "twemoji_pictogram" or "twemoji" in source.casefold():
        return (
            '<div class="image-credit"><a href="https://github.com/twitter/twemoji">'
            'Twemoji</a> - <a href="https://creativecommons.org/licenses/by/4.0/">'
            "CC BY 4.0</a></div>"
        )
    return '<div class="image-credit">Locally generated educational pictogram</div>'


def main() -> None:
    entries = load_words()
    words = unique_words(entries)
    if not ATTRIBUTION_FILE.is_file():
        raise FileNotFoundError(
            f"Missing image attribution data: {ATTRIBUTION_FILE}"
        )
    attribution_data = json.loads(
        ATTRIBUTION_FILE.read_text(encoding="utf-8")
    )
    attributions = {
        str(record["word"]).casefold(): record for record in attribution_data
    }
    deck = genanki.Deck(DECK_ID, "Spotlight 3 Class (English → Russian)")
    reverse_deck = genanki.Deck(
        REVERSE_DECK_ID, "Spotlight 3 Class (Russian -> English)"
    )
    media_files: set[str] = set()

    for entry in entries:
        word = str(entry["word"]).strip()
        transcription = str(entry["transcription"]).strip()
        translation = str(entry["translation"]).strip()
        unit = str(entry["unit"]).strip()
        unit_index = int(entry["unit_index"])
        if not word or not transcription or not translation:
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
        unit_tag = f"spotlight3_unit{unit_index:02d}_{sanitize_tag(unit)}"
        common_tags = [unit_tag, "spotlight3", "grade3"]

        deck.add_note(
            genanki.Note(
                model=MODEL,
                fields=[
                    html.escape(word),
                    html.escape(transcription),
                    html.escape(translation),
                    audio_field,
                    image_field,
                    image_credit_markup(attribution),
                    html.escape(unit),
                ],
                tags=common_tags,
                guid=genanki.guid_for("spotlight3", word, str(unit_index)),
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
                    image_credit_markup(attribution),
                    "general",
                ],
                tags=[*common_tags, "reverse"],
                guid=genanki.guid_for("spotlight3", word, "reverse", str(unit_index)),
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
