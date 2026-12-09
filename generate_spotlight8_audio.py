import shutil
import time
from pathlib import Path

import requests
from gtts import gTTS
from gtts.tts import gTTSError

from spotlight3_common import AUDIO_DIR as CLASS3_AUDIO_DIR
from spotlight3_common import audio_filename as class3_audio_filename
from spotlight4_common import AUDIO_DIR as CLASS4_AUDIO_DIR
from spotlight4_common import audio_filename as class4_audio_filename
from spotlight5_common import AUDIO_DIR as CLASS5_AUDIO_DIR
from spotlight5_common import audio_filename as class5_audio_filename
from spotlight6_common import AUDIO_DIR as CLASS6_AUDIO_DIR
from spotlight6_common import audio_filename as class6_audio_filename
from spotlight7_common import AUDIO_DIR as CLASS7_AUDIO_DIR
from spotlight7_common import audio_filename as class7_audio_filename
from spotlight8_common import AUDIO_DIR, audio_filename, load_words, unique_words


SPEECH_TEXT_OVERRIDES: dict[str, str] = {}


def reuse_existing_audio(word: str, output: Path) -> str | None:
    for grade, directory, filename in (
        (7, CLASS7_AUDIO_DIR, class7_audio_filename),
        (6, CLASS6_AUDIO_DIR, class6_audio_filename),
        (5, CLASS5_AUDIO_DIR, class5_audio_filename),
        (4, CLASS4_AUDIO_DIR, class4_audio_filename),
        (3, CLASS3_AUDIO_DIR, class3_audio_filename),
    ):
        source = directory / filename(word)
        if source.is_file() and source.stat().st_size > 100:
            shutil.copyfile(source, output)
            return f"class {grade}"
    return None


def main() -> None:
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    words = unique_words(load_words())
    failures: list[tuple[str, str]] = []

    print(f"Generating English pronunciation for {len(words)} unique words...")
    for index, word in enumerate(words, start=1):
        output = AUDIO_DIR / audio_filename(word)
        if output.is_file() and output.stat().st_size > 100:
            print(f"[{index}/{len(words)}] Exists: {word}")
            continue

        source_grade = reuse_existing_audio(word, output)
        if source_grade:
            print(f"[{index}/{len(words)}] Reused {source_grade} audio: {word}")
            continue

        speech_text = SPEECH_TEXT_OVERRIDES.get(word.casefold(), word)
        for attempt in range(1, 4):
            try:
                gTTS(
                    text=speech_text,
                    lang="en",
                    tld="com",
                    slow=False,
                    timeout=(5, 15),
                ).save(str(output))
                if output.stat().st_size <= 100:
                    raise OSError("Generated audio file is unexpectedly small")
                print(f"[{index}/{len(words)}] Saved: {word}")
                break
            except (gTTSError, OSError, requests.RequestException) as error:
                output.unlink(missing_ok=True)
                if attempt == 3:
                    failures.append((word, str(error)))
                    print(f"[{index}/{len(words)}] FAILED: {word}: {error}")
                else:
                    time.sleep(attempt * 2)
        time.sleep(0.25)

    if failures:
        details = "; ".join(f"{word}: {error}" for word, error in failures)
        raise RuntimeError(
            f"Audio generation failed for {len(failures)} words: {details}"
        )

    print(f"Audio complete: {len(words)} files in {AUDIO_DIR}")


if __name__ == "__main__":
    main()
