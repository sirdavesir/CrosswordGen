# Crossword Generation Algorithm

This document describes the algorithm used by the CrosswordGen generator and
provides a high-level time and space complexity analysis.

## Overview

The generator builds a crossword in four phases:

1. **Block pattern generation** (optional symmetry).
2. **Slot extraction** for across and down entries.
3. **Backtracking fill** using a wordlist and constraints.
4. **Clue selection** and XD serialization.

The algorithm is intentionally modular so each phase can be replaced or
optimized independently.

---

## 1. Block Pattern Generation

The grid is initialized with all open cells. The generator then places black
cells until the target density is reached. Each candidate placement is tested
for:

- **Rotational symmetry** (if enabled).
- **Minimum entry length** (no runs shorter than `min_word_length`).
- **Connectivity** (all open cells remain in a single connected region).

Candidate positions are sampled in random order. If a placement violates a
constraint, it is rolled back immediately.

### Complexity

Let `R` be rows and `C` be columns. Each placement triggers:

- A scan for short runs: `O(R*C)`.
- A connectivity check: `O(R*C)`.

If `B` blocks are placed, the total is `O(B*R*C)` in the worst case.

---

## 2. Slot Extraction

Across and down slots are extracted by scanning the grid and recording every
run of open cells with length >= `min_word_length`. Each slot is stored with
its start coordinate, direction, length, and list of coordinates.

### Complexity

Two linear scans: `O(R*C)` time and `O(S)` space for `S` slots.

---

## 3. Backtracking Fill

Slots are filled using a depth-first backtracking search:

1. Choose the **most constrained slot** (fewest candidate words).
2. Try candidate words that match the current letter pattern.
3. Place a word if it does not conflict with existing letters.
4. Recurse until all slots are filled or the backtrack budget is exhausted.

The wordlist is pre-indexed by length, so pattern matching only scans words of
the correct length.

### Complexity

Let:

- `S` = number of slots
- `W_L` = number of words of length `L`
- `W` = average candidate count after filtering

Worst-case backtracking is exponential: `O(W^S)`. The generator reduces
branching with a minimum-remaining-values heuristic, but worst-case behavior is
still exponential. The backtrack budget provides a hard cap on runtime.

Space complexity is `O(R*C + S)` for the grid, slots, and recursion stack.

---

## 4. Clue Selection

For each filled entry, the generator attempts to retrieve a clue from the
database. If no clue exists, it falls back to an empty clue string. This keeps
the output valid XD while allowing improved clue selection later.

### Complexity

If `E` is the number of entries, lookup is `O(E)` database queries in the
current implementation.

---

## Notes for Future Improvements

- Constraint propagation (e.g., arc consistency) can reduce backtracking.
- Smarter block pattern generation can reduce the number of retries.
- Clue selection can leverage quality and difficulty scores once calibrated.
