
# Generator Behavior Requirements

## 1. Core Goal
The system shall generate a fully filled, high-quality crossword puzzle given:
- Grid dimensions (`rows` × `cols`)
- Difficulty level
- Optional constraints (pre-filled grid, fixed entries, required answers)

The output must include:
- Completed grid
- Across and Down entries with numbering
- Clue lists
- Exportable structured format (JSON minimum)

---

## 2. Inputs to the Generator

### 2.1 Basic Inputs
- Grid size: integer `rows` and `cols`
- Difficulty: `easy`, `medium`, `hard` (or Monday–Saturday model)

### 2.2 Optional Inputs
1. **Pre-defined grid structure**  
   A grid with pre-placed black squares.

2. **Pre-filled letters**  
   Specific coordinates pre-filled with letters.

3. **Fixed entries with positions**  
   Theme entries or constrained placements.

4. **Required entries without fixed positions**  
   A set of answers (with or without clues) that must appear somewhere.

5. **Puzzle configuration flags**
   - Allow unchecked squares (default: off)
   - Allow rebus (future)
   - Enforce symmetry (default: on when auto-generating)

---

## 3. Outputs From the Generator

### 3.1 Mandatory Outputs
- Fully filled grid (letters + black squares)
- Across and Down numbering
- Across clue list
- Down clue list

### 3.2 Metadata
- Optional title
- Difficulty label
- Export JSON with:
  - Grid
  - Entries
  - Clues
  - Metadata

---

## 4. Generation Process Requirements

### 4.1 Hard Requirements
1. **Grid consistency**  
   Every crossing letter must be identical.

2. **No duplicate answers**  
   Unless explicitly allowed for theme purposes.

3. **Respect fixed constraints**  
   Pre-filled letters and fixed entries must remain unchanged.

4. **Connectedness**  
   Non-black cells must form a single connected region.

### 4.2 Soft Requirements (difficulty-dependent)
- Quality-weighted entry selection
- Avoid extremely obscure entries unless difficulty is high
- Prefer common, smooth fill for easy puzzles
- Restrict “tricky” constructions for easy puzzles
- Allow more proper nouns and regional/archaic forms for harder puzzles

---

## 5. Difficulty Calibration

### Easy
- Prefer high-frequency entries
- Minimize proper nouns, obscure variants
- Direct, definition-style clues

### Medium
- Balanced: some proper nouns, occasional uncommon entries
- Mix of definition and light misdirection

### Hard
- Allow obscure variants, difficult proper nouns, cultural depth
- Permit tricky or playful clueing style

---

## 6. Theme Support

### 6.1 Theme Placement
- Support fixed theme entries at specified coordinates
- May violate minimum-length rules if constructor says so

### 6.2 Flexible Theme Requirements
- Insert required entries anywhere they fit
- Preserve all structural constraints

---

## 7. Future Extensions
- Rebus handling
- Automated theme integration based on clue/entry sets
- AI-assisted clue generation
