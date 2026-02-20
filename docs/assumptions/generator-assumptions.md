# Generator Assumptions

This document records assumptions made in the generator implementation that are
not explicitly defined in the requirements.

## Data Sources

- The generator supports only **SQLite** database URLs for word and clue lookup.
- The database is expected to contain a `lexical_entries` table with
  `answer` and `length` columns (or `source_entries` as a fallback).
- The clues table is expected to use `clues.answer` and `clues.clue_text`.

## Wordlist Behavior

- Words are normalized to uppercase and filtered to alphabetic-only entries.
- Duplicate answers are rejected during puzzle fill.

## Clue Behavior

- If no clue is available for an entry, the clue is left blank.
- Difficulty matching is best-effort: the first clue with a matching
  `difficulty_label` is selected, otherwise the first clue is used.

## Grid Generation

- Block placement uses a target density but may stop early if constraints would
  be violated.
- Only 180-degree rotational symmetry is supported when symmetry is enabled.
- The minimum entry length defaults to 3 and is enforced during block placement.
- Rebus and circled squares are not generated in this version.
