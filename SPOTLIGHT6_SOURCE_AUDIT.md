# Spotlight 6 source reconciliation

## Confirmed course structure

The 2023, 14th revised edition of *Spotlight Student's Book 6* (Vaulina, Dooley, Podolyako, Evans; ISBN 978-5-09-102409-8) contains ten modules:

| Module | Title | Core vocabulary areas |
|---|---|---|
| 1 | Who's who? | family/appearance, identification, countries and nationalities |
| 2 | Here we are! | dates and birthdays, rooms/furniture, shops and neighbourhood |
| 3 | Getting around | road safety, transport, sportsmen |
| 4 | Day after day | daily routine, TV programmes, days and time |
| 5 | Feasts | preparations, celebrations, festivals |
| 6 | Leisure activities | free-time activities, games, pastimes |
| 7 | Now & then | places in the past, feelings, biographies |
| 8 | House Rules | accommodation, places in town, rules |
| 9 | Food & Refreshments | food/drink, tastes/dishes, cooking |
| 10 | Holiday Time | holiday activities, weather, weekend activities |

The source book's contents list the Word List as a separate section (WL1–WL10 in this edition). The official publisher audio companion is https://prosv.ru/audio-spotlight6-1/.

## Repository finding

The current `words_class6.json` is an exact duplicate of `words_class3.json`. Its sample unit labels and terms (for example, *Starter Unit*, *School again!*, *School subjects*, *Toys for little Betsy!*) do not match the Grade 6 module structure above. It must not be used as a trusted class 6 vocabulary source.

The earlier scraper correction to `grk=16` fixes the known copy/paste target error, but the upstream `учитесь.рф` program endpoint could not be independently retrieved during this audit. Therefore the scraper's output has not been treated as verified data.

## Safe next step

1. Obtain a machine-readable export or authorized source list for the correct 6th-grade course.
2. Confirm that it covers the ten modules above and compare its words, transcription, and translations.
3. Review the differences before replacing `words_class6.json`.
4. Only then regenerate class 6 media attribution and real-photo candidates.

Run `python audit_spotlight6_source.py` to check for the known duplicate and representative curriculum anchors. This diagnostic never changes files. A clean diagnostic is a necessary sanity check, not proof that every translation or transcription is correct.

## Reference notes

- The course structure and edition metadata are visible in the 2023 Student's Book contents.
- A publicly indexed scan of the same book exposes the Word List section; it is useful for cross-checking module coverage, but the repository should use an authorized source export rather than copying the book wholesale.
