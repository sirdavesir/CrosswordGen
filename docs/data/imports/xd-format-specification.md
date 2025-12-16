# XD Puzzle File Format (CrosswordGen)

## 1. Goals

The `.xd` format in this project is intended to be:

- A plain-text, UTF-8 format for a single crossword puzzle.
- Human-readable and easy to diff/version in git.
- Simple and regular enough for robust parsing.
- Flexible: accommodates metadata variations from multiple sources.
- A common ingest format for populating:
  - `puzzles`
  - `puzzle_entries`
  - `puzzle_clues`
  - `lexical_entries`
  - `clues`

This spec defines the canonical `.xd` format our tooling expects. 
---

## 2. File-level rules

1. **Encoding:** UTF-8.
2. **Line endings:** `\n` (Unix). Parsers SHOULD tolerate Windows/Mac endings.
3. **Comments:** Any line whose first non-whitespace character is `#` MAY be treated as a comment and skipped.
4. **Blank lines:** One or more blank lines separate major sections.
5. **Whitespace handling:**
   - Strip leading/trailing whitespace on metadata values, clue text, and answers.
   - Preserve interior whitespace in clue text.

---

## 3. High-level structure

An `.xd` file consists of the following sections in order:

1. Metadata block
2. Grid block
3. Across clues block
4. Down clues block
5. Optional extra blocks

### 3.1 BNF form

    xd-file ::= metadata-block BL grid-block BL across-clues-block BL down-clues-block (BL extra-blocks)?

    metadata-block ::= metadata-line+
    metadata-line ::= <key>: <value>

    grid-block ::= grid-row+
    grid-row ::= (<letter> | <digit> | # | . | ?)+

    across-clues-block ::= across-clue-line+
    across-clue-line ::= "A" <number> ". " <clue> " ~ " <answer>

    down-clues-block ::= down-clue-line+
    down-clue-line ::= "D" <number> ". " <clue> " ~ " <answer>

    extra-blocks ::= extra-block+
    extra-block ::= implementation-defined text

    BL ::= <newline><newline>+


XD files can include:

- Unknown metadata keys
- Unknown extra sections following the down-clue block

---

## 4. Metadata block

Each metadata line has the form:

```
<key>: <value>
```

Where:

- `<key>` consists of ASCII letters, digits, `_` or `-` (no spaces).
- `<value>` is arbitrary UTF-8 text and may contain punctuation, colons, and spaces.

Examples:

    Title: Sci-Fi Showdown [New York Times, Sunday, February 6, 2022]
    Author: Stephen McCarthy
    Editor: Will Shortz
    Copyright: © 2022, The New York Times
    Date: 2022-02-06
    Rebus: 1=WT,2=AR,3=RE,4=SK

There are no required metadata keys.  

### 4.1 The `Rebus` key

If present, the `Rebus` value is a comma-separated list of `digit=text` mappings.

Example:

```
Rebus: 1=WT,2=AR,3=RE,4=SK
```

Digits appearing in the grid represent rebus cells that logically stand for the corresponding multi-letter strings.

### 4.2 The `Special: circle` convention

If metadata contains:

```
Special: circle
```

then lowercase letters `a`–`z` appearing in the grid indicate circled cells. The logical letter value for fill/checking is the uppercase equivalent.

### 4.3 Extensibility

Additional metadata keys & values may appear. 

---

## 5. Grid block

The grid block defines the puzzle layout. It follows the metadata block after at
least one blank line.  

### 5.1 Grid row characters

Each row consists of characters:

- `.` — open cell (no prefilled letter)
- `#` — block / black square
- `A–Z` — prefilled letter (non-circled)
- `a–z` — prefilled letter in a circled cell
- `0–9` — rebus placeholder (mapping defined by `Rebus`)
- `?` — unknown/unverified (reserved)


Example rows:

    PHD#PALACE#ACCOST#HSN#
    RIO#AVATAR#YAHWEH#IPOS
    SAHARA#STAR1234#SHINNY
    #NYT#ITSBAD#DECALS#RYE


### 5.2 Constraints

- All grid rows must have the same length.
- The number of puzzle rows is inferred from the count of grid lines.

---

## 6. Clue blocks

Following the grid block and a blank line, clues appear in two sections:

1. Across clues block
2. Down clues block

The section is determined by the line prefix:

- Across clues begin with `A<number>.`
- Down clues begin with `D<number>.`

### 6.1 Clue line format

```
    A<number>. <clue> ~ <answer>
    D<number>. <clue> ~ <answer>
```

Examples:

    A1. Goal for many a T.A. ~ PHD
    A4. There's a Winter one in St. Petersburg and a Summer one in Beijing ~ PALACE

    D1. Records in advance ~ PRETAPES
    D2. Time for a shootout ~ HIGHNOON

### 6.2 Answer rules

`<answer>` is canonical grid answer:


- Contains only uppercase letters `[A-Z]+`, no spaces or punctuation
- Matches the sequence of logical letters in the corresponding grid entry (expanding rebus digits if applicable)

### 6.3 Whitespace and delimiters

- `<clue>` and `<answer>` are separated by the literal substring ` ~ `.
- `<clue>` cannot contain the `~` character.
- Leading/trailing whitespace around `<clue>` and `<answer>` MUST be stripped.

### 6.4 Consistency rules

- Each across entry in the grid should have exactly one across clue.
- Each down entry should have exactly one down clue.
- The `<answer>` should match the grid letters (after normalization and rebus expansion).
- The answer length should equal the grid entry length.

These rules are advisory. What a given parser implementation does when one or more of them are violated is implementation defined.

---

## 7. Extra / optional sections

After the down clues block, additional blocks may appear.  
Examples:

Notes:
This is a themed puzzle.

Stats:
Block count: 42

Parsers can ignore unknown extra sections or store them as raw metadata.

## 8. Summary

The `.xd` format specifies:

1. A flexible metadata block  
2. A strict row-based grid block with letters, blocks, digits (rebus markers), and optional `?`'s
3. An across-clues block using the pattern `A<number>. clue ~ ANSWER`  
4. A down-clues block using `D<number>. clue ~ ANSWER`  
5. Optional trailing metadata sections  

This is the canonical `.xd` specification for the CrosswordGen project.
