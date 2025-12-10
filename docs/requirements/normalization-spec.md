
# Answer Normalization & Filtering Specification (v0)

This document describes how raw words from upstream sources (e.g., SCOWL)
are **normalized** into crossword-ready answers and which entries are
**filtered out** before becoming canonical `LexicalEntry` records.

The goal is to support standard American-style crossword grids:
- answers are uppercase A–Z only,
- no digits in the final grid,
- punctuation and spaces are removed,
- diacritics are stripped to plain ASCII letters.

This spec is intentionally simple and conservative for v0. It can be refined
later without changing the overall data model.

---

## 1. Input

The normalization process operates on a raw word string from a source
record, e.g.:

- `3-D`
- `a.`
- `café`
- `New York`
- `O'ER`

For SCOWL, this is the `word` column from the `scowl_v0` view, stored as
`SourceEntry.raw_word`.

---

## 2. Normalization Steps

Given a raw word `w`, the normalization function performs the following
steps:

1. **Uppercase**
   - Convert `w` to uppercase.
     - Example: `New York` → `NEW YORK`

2. **Unicode normalization & diacritic stripping**
   - Apply Unicode NFKD normalization to decompose characters into base +
     combining marks.
   - Remove all combining diacritic marks.
     - Example: `CAFÉ` → `CAFE`

3. **Strip non-letter characters**
   - Remove any character that is not an ASCII letter `A`–`Z`.
   - This removes:
     - digits (`0`–`9`),
     - spaces,
     - punctuation (hyphens, apostrophes, periods, slashes, etc.),
     - other non-letter symbols.
   - Examples:
     - `3-D` → `D`
     - `A.` → `A`
     - `NEW YORK` → `NEWYORK`
     - `O'ER` → `OER`

4. **Result**
   - The remaining string is the normalized crossword answer form.

If, after these steps, the result is an empty string, the entry is discarded
and **no `LexicalEntry` is created** for it.

---

## 3. Length & Validity Filtering

After normalization:

1. Compute `length = len(answer)`.

2. Apply a **minimum length** rule:
   - Default: `min_length = 3`.
   - If `length < min_length`, the entry is *not* promoted to a
     `LexicalEntry` by the SCOWL import process.
   - Rationale:
     - Standard American crosswords rarely use 2-letter entries, and almost
       never 1-letter entries.
     - Theme entries or special cases that violate this rule can be added
       manually later.

3. Entries that produce a normalized answer containing only letters but
   are shorter than `min_length` may still be retained as `SourceEntry`
   records for reference, but they will not be part of the canonical
   `LexicalEntry` set.

---

## 4. Mapping to Data Model

During import (e.g., from SCOWL):

- For each source row:
  - `SourceEntry.raw_word` = original `word` from the source.
  - `answer` = result of the normalization steps above, or `NULL`
    if empty.
  - `length` = length of `answer`, or `NULL` if empty.

- If `answer` is non-empty and `length >= min_length`:
  - Find or create a `LexicalEntry` with:
    - `answer` = `answer`
    - `length` = `length`
    - `language` = `"en"` (for SCOWL)
  - Link the `SourceEntry` to that `LexicalEntry` via `lexical_entry_id`.

- If `answer` is empty or too short:
  - `SourceEntry` may still be stored for reference (with `lexical_entry_id`
    left `NULL`), but no `LexicalEntry` is created.

This approach allows the system to:
- keep a record of everything the source contained,
- while maintaining a clean, crossword-legal canonical answer set.

---

## 5. Notes & Future Extensions

- The normalization rules apply uniformly across sources for v0.
  If future sources require different treatment, the normalization logic
  can be parameterized per-source without changing the stored data shape.

- Additional filters (e.g., banning certain characters or patterns even if
  they are technically A–Z) can be layered on top of this spec later.

- If we decide to allow digits, rebus entries, or other non-standard
  constructions in the grid, this spec can be extended with configuration
  flags, rather than replaced.
