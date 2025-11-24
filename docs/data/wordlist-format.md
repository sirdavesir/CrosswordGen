# Wordlist Import Format (CSV)

This document describes the CSV format for importing wordlists into the
crossword generator database.

## File Location

By convention, wordlist files live under:

- `data/wordlists/wordlist_<source>.csv`

but the import scripts accept any path.

## Encoding and Delimiters

- Encoding: UTF-8
- Delimiter: comma
- First row: header row with column names

## Columns

**Required**

- `answer` (string)  
  The entry exactly as it should appear in the grid. Typically stored in
  uppercase (the importer will normalize to upper-case).

- `length` (int)  
  The length of the entry **as it appears in the grid**. We recommend
  counting only letters and ignoring spaces and hyphens for American-style
  crosswords. For example:

  - `NEW YORK` → `length = 7`
  - `PART-TIME` → `length = 8`

**Recommended**

- `freq` (int)  
  A frequency score or rank. Semantics are flexible, but higher values
  should indicate more common entries.

- `quality_score` (float)  
  A precomputed desirability score (e.g., 0.0–1.0 or 0–100). If omitted,
  the system may assign a default later.

- `pos` (string)  
  Part of speech, e.g.:
  - `noun`
  - `verb`
  - `adj`
  - `phrase`
  - `abbrev`

- `tags` (string)  
  Pipe- or comma-separated tags describing the entry, such as:
  - `person|music|proper_noun`
  - `abbr|science`
  - `crosswordese|archaic`

- `language` (string)  
  ISO language code, e.g.:
  - `en`
  - `es`
  - `fr`

  Default is `en` if not provided.

- `source` (string)  
  Where this entry came from, e.g. `wordfreq_en`, `custom`, `nyt_corpus`.

- `notes` (string)  
  Free-form notes about the entry.

## Example

```csv
answer,length,freq,quality_score,pos,tags,language,source,notes
CAT,3,1500,0.95,noun,animal|common,en,wordfreq_en,
NEW YORK,7,800,0.9,proper_noun,place|city|usa,en,custom,"treated as 7 letters, ignore space"
OER,3,50,0.3,other,crosswordese|archaic,en,legacy_list,"archaic form of 'o'er'"
AI,2,2000,0.7,abbrev,tech|abbrev,en,wordfreq_en,
```

## Import Behavior

The import script:

- Normalizes `answer` to upper-case.
- Parses `length` as an integer.
- Parses `freq` and `quality_score` if present; otherwise leaves them as
  `NULL`.
- Fills missing `language` with `"en"` by default.
- Stores all columns in the `entries` table, where possible.
