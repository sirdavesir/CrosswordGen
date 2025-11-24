# Clue Import Format (CSV)

This document describes the CSV format for importing clues into the
crossword generator database.

## File Location

By convention, clue files live under:

- `data/clues/clues_<source>.csv`

but the import scripts accept any path.

## Encoding and Delimiters

- Encoding: UTF-8
- Delimiter: comma
- First row: header row with column names

## Columns

**Required**

- `answer` (string)  
  The answer this clue corresponds to. Must match the normalization rules
  for entries (typically upper-case, with consistent handling of spaces and
  hyphens).

- `clue` (string)  
  The clue text.

**Recommended**

- `difficulty` (string)  
  A categorical difficulty label, e.g.:
  - `easy`, `medium`, `hard`
  - or `mon`, `tue`, `wed`, `thu`, `fri`, `sat`, `sun`

- `type` (string)  
  Clue type, such as:
  - `definition`
  - `trivia`
  - `pun`
  - `wordplay`
  - `cryptic`

- `source` (string)  
  Publication or source identifier, e.g.:
  - `NYT`
  - `LATimes`
  - `Custom`

- `source_date` (date, `YYYY-MM-DD`)  
  Original publication date, if known.

- `author` (string)  
  Constructor or editor name.

- `language` (string)  
  Language code, e.g. `en`. Defaults to `en` if omitted.

- `notes` (string)  
  Free-form notes about the clue.

## Example

```csv
answer,clue,difficulty,type,source,source_date,author,language,notes
CAT,Feline pet,easy,definition,Custom,2025-01-01,Your Name,en,
NEW YORK,The Big Apple,medium,trivia,Custom,2025-01-01,Your Name,en,
OER,Poetic 'over',medium,definition,Legacy,2001-05-12,,en,"archaic / crosswordese"
AI,Field for ChatGPT,medium,trivia,Custom,2024-12-01,Your Name,en,
```

## Import Behavior

The import script:

- Normalizes `answer` to upper-case.
- Uses `difficulty`, `type`, `source`, `source_date`, `author`, `language`,
  and `notes` when present.
- Defaults `language` to `"en"` when omitted.
- Stores all columns in the `clues` table where possible.
