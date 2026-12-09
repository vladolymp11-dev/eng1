# Spotlight 6 source reconciliation

## Confirmed source and course structure

The site's catalogue identifies **6 класс, Английский в фокусе, Spotlight 6**. The user has confirmed that its programme page is:

- https://xn--e1af2acdy3b.xn--p1ai/programma.php?grk=2

Therefore the correct programme parameter for Grade 6 is **grk=2**. Do not infer the grade from the numeric parameter: the user has independently confirmed that grk=8 is Grade 3. The Spotlight 6 scraper must use grk=2.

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

An earlier scraper change pointed at `grk=16`; that was an unverified assumption and is incorrect. The scraper now points at the user-confirmed `grk=2` programme. Its module-title guard is retained to prevent silently scraping an unrelated course.

## Safe next steps

1. Run the scraper against the confirmed `grk=2` endpoint and verify that it returns the ten expected Spotlight 6 modules.
2. Check the word list, transcriptions, and translations for completeness and obvious parsing errors.
3. Compare the scraped data with the published course structure and review the differences before replacing `words_class6.json`.
4. Only after the vocabulary is verified, regenerate class 6 media attribution and real-photo candidates. Do not refresh class 6 images from the known-incorrect vocabulary.

Run `python audit_spotlight6_source.py` to check for the known duplicate and representative curriculum anchors. This diagnostic never changes files. A clean diagnostic is a necessary sanity check, not proof that every translation or transcription is correct.

## Reference notes

- The site's catalogue lists Spotlight 6 under Grade 6: https://xn--e1af2acdy3b.xn--p1ai/katalog.php
- The programme URL above was supplied and confirmed by the user.
- A publicly indexed scan of the 2023 Student's Book is useful for cross-checking module coverage; use an authorized source export rather than copying the book wholesale.
