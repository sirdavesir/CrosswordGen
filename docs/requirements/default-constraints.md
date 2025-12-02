
# Default Crossword Constraints

## 1. Grid Structure Constraints

### 1.1 Hard (Default)
1. **Rectangular grid**  
   Fixed row and column count.

2. **Fully connected**  
   No isolated open regions.

3. **Minimum entry length = 3**  
   Except when overridden by user for theme purposes.

4. **Valid across/down entries**  
   Every entry must be continuous and follow grid rules.

---

## 2. Structural Defaults

### 2.1 Symmetry
- Default: 180° rotational symmetry when auto-generating blocks
- Disabled automatically when the user provides a grid

### 2.2 Block percentage
- Recommended defaults:
  - 15×15: ≤ 16–18% black squares
  - Larger grids scale similarly

(Not enforced strictly unless user configures it.)

---

## 3. Entry-Level Constraints

### 3.1 Hard
- No duplicate answers in a single puzzle
- Pre-filled letters must remain unchanged

### 3.2 Soft
- Penalize extremely obscure or technical entries
- Penalize offensive or inappropriate entries (unless puzzle is themed)
- Limit excessive proper nouns for easy/medium puzzles
- Penalize unusual variants unless difficulty is high

---

## 4. Tag-Driven Soft Constraints

The system uses entry tags, not POS, as soft indicators:
- `proper_name`
- `british_spelling`
- `archaic`
- `slang`
- `technical`
- `offensive`
- `region:*`
- `variant:*`
- `pos_class:*`

These adjust quality and difficulty but do **not** prohibit entries.

---

## 5. Clue Constraints

### 5.1 Hard Constraints
1. Clue may not contain the answer directly.
2. No duplicate clues for different entries.

### 5.2 Soft Constraints (Difficulty)
- Easy: direct definitions; avoid tricky wordplay
- Medium: balanced mix
- Hard: allow misdirection, cryptic-style wordplay, obscure references

### 5.3 Variant-signaling
- If an entry has tags like `archaic`, `british_spelling`, the clue must indicate that.

---

## 6. Theme Exceptions

Theme answers may:
- Be shorter than usual (2-letter, even 1-letter in rare acrostic-style puzzles)
- Force odd letter patterns
- Use rare or variant spellings
- Be multi-entry spanning phrases or quotes

These constraints override defaults **only for those entries**.

---

## 7. Summary of Defaults

| Constraint | Default | Override Allowed |
|-----------|---------|------------------|
| Minimum entry length | 3 | Yes |
| Symmetry | On | Yes |
| Duplicate answers | No | Only theme exceptions |
| Regional/archaic entries | Allowed | Tagged; affects difficulty |
| Proper noun density | Limited | Difficulty-dependent |
| Offensive terms | Blocked | Yes (theme) |
| Pre-filled squares | Mandatory | No |

---

## 8. Notes
These are deliberately flexible.  
Constructors often break “rules” intentionally—our system must enforce structure **only where appropriate** and remain adaptable everywhere else.
