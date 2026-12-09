import time

import requests
from gtts import gTTS
from gtts.tts import gTTSError

from spotlight4_common import AUDIO_DIR, audio_filename, load_words, unique_words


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

        for attempt in range(1, 4):
            try:
                gTTS(text=word, lang="en", tld="com", slow=False).save(str(output))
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
