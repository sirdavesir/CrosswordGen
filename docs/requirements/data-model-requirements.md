
# Data Model Requirements

This document describes the data model requirements for the crossword generator
project. It is **conceptual** and is intended to guide the design of the database
schema (tables, relations, indexes) without locking us into a specific SQL
dialect or ORM implementation.

The focus is on supporting:

- High-quality entry (answer) selection
- Difficulty-aware clue selection
- Flexible puzzle generation with themes and constraints
- Integration of multiple upstream wordlist sources (e.g., SCOWL)
- Long-term curation and refinement of lexical data

---

## 1. Design Principles

1. **Separation of concerns**
   - Distinguish between **raw imported data** and **canonical data** used by
     the generator.
   - Keep puzzle-specific data (what appeared in a particular puzzle) separate
     from global lexical data (what words exist and how good they are).

2. **Provenance**
   - Track where each piece of data came from (source, version).
   - Enable re-importing and recomputing derived fields without losing history.

3. **Tag-centric quality model**
   - Use flexible tags to describe properties of entries:
     - `proper_name`, `british_spelling`, `archaic`, `slang`, `technical`,
       `offensive`, `region:GB`, `variant:secondary`, `pos_class:upper`, etc.
   - Priority is on tags and frequency/quality scores, not on grammatical POS.

4. **Difficulty-aware**
   - Data must support difficulty scoring:
     - Frequency / commonness.
     - Obscurity, regionality, archaic usage.
     - Proper nouns and cultural specificity.

5. **Extensibility**
   - Allow new sources, new tags, new metrics, and new export formats with
     minimal schema disruption.

---

## 2. Core Entities

### 2.1 LexicalEntry (Canonical Entry)

Represents a word or phrase that can appear as an answer in the grid.

**Required fields:**

- `id` (internal identifier)
- `answer` (canonical answer string, e.g. `NEW YORK`, `OER`, `3-D`)
- `length` (integer, consistent with crossword grid usage — typically excludes
  spaces and hyphens)
- `language` (e.g. `en`)

**Quality and metrics:**

- `frequency_score` (integer or float)
  - Higher = more common / more desirable, derived from SCOWL size and/or
    other corpora.
- `quality_score` (float)
  - Overall desirability as fill; may incorporate:
    - Frequency
    - Tags (e.g. penalize `offensive`, `very_obscure`, `variant:secondary`)
    - Editorial overrides.

**Descriptive metadata:**

- `tags` (string or structured relation)
  - Encodes semantic properties, such as:
    - `proper_name`
    - `british_spelling`
    - `archaic`
    - `slang`
    - `technical`
    - `offensive`
    - `region:US`, `region:GB`, etc.
    - `pos_class:upper`, `pos_class:special`
    - `usage:informal`, `usage:formal`
- `base_pos` (optional; e.g. `n`, `v`, `adj`, `abbr`)
  - Retained as low-priority metadata.
- `notes` (free text)
- `source_summary` (free text summary of how this entry was derived, optional)

**Provenance:**

- `primary_source_id` (reference to a Source record)
- Optionally, a link to one or more SourceEntry records used to compute this
  canonical entry.

**Constraints:**

- `answer` must be unique within the canonical entries table.
- `length` must be consistent with the normalized crossword representation.

---

### 2.2 SourceEntry (Source-Specific Entry)

Represents a single word entry as provided by an upstream source (e.g., SCOWL,
another wordlist, custom imports).

**Required fields:**

- `id`
- `source_id` (link to Source)
- `raw_word` (string as present in source)
- `answer` (string after normalization, e.g., uppercased)
- `length` (integer; normalized, as used in crossword grids)

**Source-specific metadata (examples from SCOWL):**

- `size` (SCOWL size band; frequency proxy)
- `category` (source category)
- `region`
- `tag` (source-specific tag)
- `usage_note`
- `base_pos`
- `pos` / `pos_category` / `pos_class`
- `spelling`
- `variant_level`
- `legacy_level`
- `raw_metadata_json` (optional, to capture all original fields structurally)

**Relation to LexicalEntry:**

- Many SourceEntry rows may map to one LexicalEntry (same `answer`).
- This mapping can be:
  - Implicit (based on `answer`) or
  - Explicit (foreign key from SourceEntry to LexicalEntry), depending on
    implementation.

---

### 2.3 Source

Describes an external data source (wordlist, corpus, crossword archive, custom
input, etc.).

**Fields:**

- `id`
- `name` (e.g., `SCOWL`, `wordfreq_en`, `CustomUserList`)
- `version` (string or semantic version)
- `description` (text)
- `license` (text or enum)
- `url` (optional)
- `import_date`
- `notes`

**Use:**

- Each SourceEntry and Clue can be associated with a Source.
- Facilitates auditing, re-importing, and license compliance.

---

### 2.4 Clue

Represents a clue text associated with an answer.

**Required fields:**

- `id`
- `answer` (string, normalized to match LexicalEntry.answer)
- `clue_text` (string)
- `language` (e.g., `en`)

**Metadata:**

- `difficulty_label` (optional; e.g., `easy`, `medium`, `hard`, `mon`, `sat`)
- `clue_type` (e.g., `definition`, `pun`, `wordplay`, `trivia`, `cryptic`)
- `source_id` (Source)
- `source_date` (date, if known)
- `author` (string)
- `usage_tags` (string or relation)
  - e.g., `humorous`, `themed`, `pop_culture`, `sports`

**Constraints:**

- `(answer, clue_text, source_id)` should be unique to avoid exact duplicates.
- Clues for a given answer should be retrievable and filterable by difficulty
  and type.

---

### 2.5 Puzzle

Represents a generated or authored puzzle.

**Required fields:**

- `id`
- `title` (optional)
- `rows`
- `cols`
- `difficulty_label` (e.g., `easy`, `medium`, `hard`, or day-of-week style)
- `created_at`
- `author` (optional)
- `source` or `context` (e.g. `auto-generated`, `imported`, `manual_edit`)

**Grid storage:**

- `grid_json` or equivalent structured representation:
  - Letters and black squares.
  - May include numbering and cell coordinates.
  - Indicates which cells, if any, are circled.
  - Indicates which cells, if any, are rebuses and what letters they "contain".

**Summary metrics:**

- `black_square_count`
- `entry_count`
- `quality_score` (overall puzzle quality assessment)
- `theme_description` (optional text)

---

### 2.6 PuzzleEntry

Represents a single across or down entry in a specific puzzle.

**Fields:**

- `id`
- `puzzle_id` (Puzzle)
- `number` (clue number as seen by solvers)
- `direction` (`across` or `down`)
- `row`, `col` (starting position)
- `length`
- `answer` (string, as used in the grid)
- `lexical_entry_id` (optional link to LexicalEntry)
- `is_theme_entry` (boolean)
- `flags` (string or JSON; e.g., `override_min_length`, `rebus`)

**Constraints:**

- `(puzzle_id, number, direction)` must be unique.
- `answer` must be compatible with the puzzle grid at the stored position.

---

### 2.7 PuzzleClue

Links a Clue to a PuzzleEntry.

**Fields:**

- `id`
- `puzzle_entry_id`
- `clue_id` (optional, if using a Clue from the database)
- `clue_text` (the actual clue used; may be copied/edited from Clue)
- `difficulty_label` (derived or overridden for this puzzle)

**Constraints:**

- One PuzzleEntry must have exactly one associated clue for each direction.
- Clue text used in the puzzle is immutable for archival purposes, even if the
  underlying Clue record is later edited.

---

## 3. Relationships Overview

- **Source**
  - 1:N to SourceEntry
  - 1:N to Clue

- **LexicalEntry**
  - Aggregates data from one or more SourceEntry rows.
  - 1:N to Clue (via `answer`).
  - 1:N to PuzzleEntry (optional).

- **SourceEntry**
  - N:1 to Source
  - N:1 (optionally) to LexicalEntry

- **Clue**
  - N:1 to Source
  - N:1 to LexicalEntry (via `answer`) or by explicit foreign key.

- **Puzzle**
  - 1:N to PuzzleEntry

- **PuzzleEntry**
  - N:1 to Puzzle
  - N:1 to LexicalEntry (optional)
  - 1:1 to PuzzleClue

- **PuzzleClue**
  - N:1 to PuzzleEntry
  - N:1 to Clue (optional; may be null if fully ad-hoc)

---

## 4. Non-Functional Requirements (Data Layer)

1. **Performance**
   - Efficient lookup by:
     - `answer` and `prefix` (for fill engine).
     - `tags` and `quality_score` (for quality-based filtering).
   - Indexes on:
     - `LexicalEntry.answer`
     - `LexicalEntry.length`
     - `LexicalEntry.frequency_score`, `quality_score`
     - `Clue.answer`
     - `PuzzleEntry.puzzle_id`

2. **Scalability**
   - Support hundreds of thousands to millions of entries.
   - Support tens to hundreds of thousands of clues.

3. **Portability**
   - Schema should be compatible with both SQLite (dev/test) and MySQL (prod).

4. **Auditability**
   - Ability to trace a puzzle entry back to its LexicalEntry and SourceEntry
     sources when needed.

---

## 5. Tag Representation Requirements

We must support querying on tags such as:
- “entries with `proper_name` tag”
- “entries where `region:GB` is present”
- “entries tagged `offensive` to exclude them”

Two main design options (to be chosen at schema-design time):

1. **Single text column (e.g., `tags` as `|`-separated)**
   - Simple implementation.
   - Easy to store/modify.
   - Querying by tag requires `LIKE` operations or application-level filtering.

2. **Normalized tag table**
   - `Tag` table and a join table `EntryTag`.
   - Easier, more efficient querying by tag.
   - More complex schema and joins.

**Requirement:**  
Whatever representation is chosen, it must support:

- Efficient filtering by specific tags or tag prefixes (e.g., `region:`).
- Easy extension with new tags.

---

## 6. Open Design Decisions

The following items remain to be decided during schema design:

1. **Tag Storage Strategy**
   - Text column vs normalized tag tables vs hybrid approach.

2. **LexicalEntry vs SourceEntry linkage**
   - Implicit (via `answer`) or explicit FK relationship.
   - Whether to retain SourceEntry rows indefinitely or treat them as ephemeral
     import-time artifacts.

3. **Frequency vs Quality**
   - Exact scaling and combination rules for `frequency_score` and
     `quality_score`.
   - Whether to store:
     - Multiple frequency metrics (e.g., SCOWL size + corpus counts).
     - A single blended value.

4. **Language Scope**
   - Initial focus is English (`en`), but the model should be extendable to
     other languages.
   - Need to decide if `LexicalEntry` is always language-specific or shared
     across languages with per-language variants.

5. **Puzzle Storage**
   - Whether to store grid and metadata as:
     - Single JSON column, or
     - Fully normalized cells table.
   - Trade-off between simplicity (JSON) and rich queries (normalized cells).

6. **Clue Versioning**
   - Whether to:
     - Treat Clues as immutable, or
     - Allow editing with some kind of version history.

---

## 7. Summary

This data model is centered around:

- **LexicalEntry** as the canonical answer unit.
- **SourceEntry** as per-source raw data feeding into LexicalEntry.
- **Clue** as answer-specific clue variants.
- **Puzzle / PuzzleEntry / PuzzleClue** as the record of generated or authored
  puzzles.

SCOWL and other wordlists are treated as **sources** feeding into a curated,
tag-rich LexicalEntry table that the generator uses to construct high-quality
crossword puzzles.
