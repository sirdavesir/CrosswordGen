
# Tag & Difficulty Specification (v0)

This document defines how **tags** and **difficulty metadata** are represented
and interpreted in the crossword generator. It is intentionally **lean and
flexible**:

- We describe *how* tags work and *how we intend to use them now*.
- We **do not** freeze a closed set of “official” tags.
- New sources are free to introduce new tag “families” and values at any time.

Performance optimizations (indexes, auxiliary tables, etc.) are **explicitly
out of scope** for this version. First we make the model correct and flexible;
later we can make it fast.

---

## 1. Design Goals

1. **Flexibility**
   - Tags are free-form strings.
   - The system must handle new tag “families” and values without schema changes.

2. **Context-awareness**
   - Tags attach primarily to **Clues** (answer + sense), not just to bare
     strings.
   - Lexical entries (answers) may derive summary tags from their clues and
     from upstream wordlists, but that is a secondary, convenience layer.

3. **Difficulty as policy over features**
   - Difficulty is not baked into an answer.
   - Difficulty is expressed as:
     - labels on clues and puzzles, and
     - policies over tags (e.g., “easy puzzles exclude vulgar tags”).

4. **Correctness over speed**
   - v0 assumes tags are stored as small, flexible collections (lists/sets of
     strings), without extra indexing structures.
   - We accept slower queries in exchange for a simpler and more adaptable model.

---

## 2. Tag Model

### 2.1 What is a tag?

A **tag** is a short string label describing some attribute of:

- a **Clue** (primary),
- a **Lexical entry (answer)**, or
- optionally a **Puzzle** or **PuzzleEntry**.

Tags are:

- **Opaque strings** to the storage layer.
- Interpreted by application logic and difficulty policies.
- Case-sensitive or case-insensitive by convention (we recommend lowercase).

Examples of tag strings:

- `vulgar-1`
- `sexual-2`
- `slur-1`
- `offensive-3`
- `slang-2`
- `archaic-1`
- `domain:medical`
- `region:GB`
- `name:person`
- `clue_style:pun`
- `pop_culture`

The system does not require tags to conform to any specific pattern, but the
application will **treat certain prefixes and patterns specially** where useful.

---

### 2.2 Where tags live

Tags can be attached to:

1. **Clue-level tags (primary)**
   - Tags on a Clue describe the **meaning and style of that particular
     answer–clue pairing**.
   - Typical uses:
     - mark a clue as `vulgar-1`, `sexual-2`, `slur-1`;
     - indicate domain (`domain:medical`, `domain:sports`);
     - indicate style (`clue_style:pun`, `clue_style:definition`).

2. **LexicalEntry-level tags (derived / conservative)**
   - Tags on a Lexical entry summarize information about the **answer string
     itself**, drawn from:
     - upstream wordlists (e.g., SCOWL usage notes),
     - the union of tags observed across its Clues.
   - This is primarily used for:
     - global filtering (“never use entries that *ever* appear with `slur-*`”),
     - safety modes (kid-safe, family-safe).
   - It is acceptable for Lexical tags to be a **partial, cached view** of
     Clue tags rather than perfectly synchronized.

3. **Puzzle and PuzzleEntry tags (optional)**
   - Puzzles or specific entries may have tags indicating theme or editorial
     decisions, such as `theme:british_spelling`, `mode:kid_safe`, etc.
   - This is an extension point and not required for core generation.

---

### 2.3 Tag representation (v0)

Implementation details (to be decided per language/ORM), but conceptually:

- Tags are stored as a **set/list of strings** per entity.
- No separate `Tag` table is required for v0.
- Queries on tags may involve:
  - scanning tag sets in memory,
  - simple substring/prefix checks (`tag.startswith("vulgar-")`),
  - or case-insensitive equality checks.

Later versions may introduce:

- tag normalization tables,
- indexes for common tag prefixes, etc.

---

## 3. Tag Conventions (Current Practice)

The following conventions describe **how we intend to use tags now**. They are
not a closed or exhaustive list; new tags may be added as needed.

### 3.1 Sensitivity / content tags (with severity)

We adopt a SCOWL-inspired convention where certain sensitive categories carry
a numeric suffix indicating severity or intensity:

- `vulgar-1`, `vulgar-2`, `vulgar-3`
- `offensive-1`, `offensive-2`, `offensive-3`
- `slur-1`, `slur-2`, `slur-3`
- `sexual-1`, `sexual-2`

Guidelines:

- Lower numbers (1) are more explicit or harsher.
- Higher numbers (2, 3) are milder or more borderline.
- The exact semantics are editorial; they may be refined over time.

Examples:

- `fuck` (as a crude expletive): `vulgar-1`
- `ass` (in a certain sense): `vulgar-3`
- a racial slur: `slur-1`, usually with `offensive-1`
- `clitoris`, `fellatio`: `sexual-1` (explicitly sexual terms; not vulgar per
  se but adult content)

Words like `male` or `nipple` are not automatically tagged `sexual-*`; they may
have no sensitivity tag unless a specific clue uses them in a sexual context.

These tags are primarily **clue-level**; LexicalEntry-level may store a derived
“has_any_vulgar_usage” tag only if useful.

---

### 3.2 Register / style tags

To describe tone, era, and formality:

- `slang-1`, `slang-2`, `slang-3`
- `archaic-1`, `archaic-2`
- `formal-1`
- `jocular-1`
- `humorous-1`

Examples:

- Modern niche slang term: `slang-1`
- Widely known informal term: `slang-3`
- Shakespeare-era term rarely seen today: `archaic-1`
- Old-fashioned but still recognized: `archaic-2`

These may appear on both Clues and Lexical entries, but are most accurate on
Clue usage.

---

### 3.3 Domain / topic tags

Tags indicating subject area:

- `domain:medical`
- `domain:legal`
- `domain:computing`
- `domain:math`
- `domain:sports`
- `domain:music`
- `domain:film_tv`
- `domain:literature`
- `domain:science`
- `domain:religion`
- `domain:politics`
- `domain:pop_culture`

A clue like “Blood cell disorder” for `ANEMIA` might carry `domain:medical`.
A clue referencing a specific TV show may carry `domain:film_tv` or
`domain:pop_culture`.

---

### 3.4 Regional / spelling tags

To capture geographical usage and spelling variants:

- `region:US`, `region:GB`, `region:CA`, `region:AU`, etc.
- `spelling:american`, `spelling:british`, `spelling:canadian`, `spelling:australian`

Example:

- `colour` as an answer:
  - Tags: `region:GB`, `spelling:british`
- `cheque` (bank check):
  - Tags: `region:GB`, `region:CA`, `spelling:british`

At clue level, a clue that relies on a non-US spelling should typically add a
hint tag (and the clue text itself should contain a region hint, e.g., “Brit.
spelling of …”).

---

### 3.5 Name / entity tags

To identify proper nouns and entity types:

- `name:person`
- `name:place`
- `name:brand`
- `name:title`
- `name:fictional`
- `name:myth`

Both Lexical entries and Clues may carry such tags:

- Entry `PARIS` might have `name:place`.
- A clue “Actress ___ Stone” might carry `name:person`, and the Lexical entry
  `STONE` might or might not be tagged depending on general usage.

---

### 3.6 Clue-style tags

To classify the clue’s style and solving experience:

- `clue_style:definition`
- `clue_style:pun`
- `clue_style:wordplay`
- `clue_style:cryptic`
- `clue_style:trivia`
- `clue_style:quote`
- `clue_style:fill_in_the_blank`

These are **Clue-only** tags, used to tune puzzle feel and difficulty, not
entry selection.

---

### 3.7 Other tags

The system may encounter or introduce other tags over time. Anything not
recognized by current logic should be:

- Stored as-is.
- Ignored or treated as neutral unless and until specific handling is added.

---

## 4. Difficulty Metadata

Difficulty is modeled as metadata on **Clues** and **Puzzles**, not on answers.

### 4.1 Clue difficulty

Each Clue may include:

- `difficulty_label` (string)
  - Example values: `easy`, `medium`, `hard`, or `mon`, `tue`, …, `sat`.
- Optional `difficulty_score` (numeric, 1–10, editorial).

These are **advisory** labels, not guaranteed truth. Difficulty is ultimately
a function of:

- the answer’s familiarity,
- the clue’s wording and style,
- the solver’s background.

Tags (e.g., `slang-*`, `domain:medical`, `vulgar-*`, `archaic-*`,
`clue_style:pun`) provide the features from which difficulty policies can be
derived.

---

### 4.2 Puzzle difficulty

Each Puzzle may have:

- `difficulty_label` (e.g., `easy`, `medium`, `hard`, `mon`–`sat`)
- Optional `difficulty_profile` name or key (e.g., `family_friendly_ez`, `saturday_themeless`)

The **puzzle difficulty profile** is an application-level concept that specifies:

- Which tags are:
  - **forbidden**,
  - **discouraged**,
  - **neutral**,
  - **encouraged**.

Examples (non-binding, illustrative only):

- **Easy / Monday profile**
  - Forbid: `vulgar-*`, `slur-*`, `sexual-*`, `offensive-*`
  - Discourage: `archaic-*`, `slang-1`, `domain:medical`, `domain:legal`
  - Encourage: `clue_style:definition`, `domain:general`, `domain:pop_culture`

- **Hard / Saturday profile**
  - Forbid: `slur-*` (editorial choice)
  - Allow: `vulgar-2/3`, `sexual-*` (depending on settings)
  - Encourage: `clue_style:pun`, `clue_style:wordplay`, niche `domain:*`

These policies are **not part of the storage model**; they belong in the
generation logic and configuration, which can be modified without changing the
underlying data schema.

---

## 5. Tag–Difficulty Interaction (Conceptual)

During puzzle generation, the system may:

1. Filter out candidate answers/clues whose tags violate the puzzle’s difficulty
   profile (hard blocks).
2. Score remaining candidates based on:
   - clue difficulty_label,
   - tag patterns (e.g., `domain:*`, `slang-*`, `archaic-*`),
   - entry frequency and other intrinsic features.
3. Prefer candidates whose tag patterns align with the target difficulty.

No single scalar “quality” is required in the data model. Instead, **tags +
difficulty labels** form the basis for puzzle-specific scoring and selection.

---

## 6. Extensibility

The tag and difficulty model is designed to accommodate new sources and new
tagging schemes:

- New wordlists may introduce tags we have never seen before.
  - The system should store them unchanged.
  - The generator may initially ignore them.
- Editorial decisions may introduce new tag families (`theme:*`,
  `mode:*`, etc.) without schema changes.
- Over time, application logic can be extended to treat new tags specially,
  but the data model remains stable.

There is no requirement to “register” or predeclare tags. Conventions described
here are best practices for **current** usage, not hard constraints on future
data.
