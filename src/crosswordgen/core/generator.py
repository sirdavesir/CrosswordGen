from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import date
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from crosswordgen.data.clue_source import ClueSource
from crosswordgen.data.word_bank import WordBank, load_words_from_file, load_words_from_sqlite

from .grid import Grid


Coordinate = Tuple[int, int]


@dataclass(frozen=True)
class EntrySlot:
    direction: str
    row: int
    col: int
    length: int
    positions: Tuple[Coordinate, ...]


@dataclass
class Entry:
    number: int
    direction: str
    row: int
    col: int
    answer: str
    clue: str


@dataclass
class GeneratedPuzzle:
    grid: Grid
    across_entries: List[Entry]
    down_entries: List[Entry]
    metadata: Dict[str, str]


@dataclass
class GeneratorConfig:
    rows: int
    cols: int
    seed: Optional[int] = None
    min_word_length: int = 3
    enforce_symmetry: bool = True
    block_density: float = 0.17
    max_backtracks: int = 15000
    difficulty: Optional[str] = None
    wordlist_path: Optional[str] = None
    database_url: Optional[str] = None


class CrosswordGenerator:
    """Generate a filled crossword grid with clues."""

    def generate(self, config: GeneratorConfig) -> GeneratedPuzzle:
        rng = random.Random(config.seed)
        grid = Grid(config.rows, config.cols)

        block_mask = _generate_block_mask(
            rows=config.rows,
            cols=config.cols,
            min_word_length=config.min_word_length,
            block_density=config.block_density,
            enforce_symmetry=config.enforce_symmetry,
            rng=rng,
        )
        _apply_block_mask(grid, block_mask)

        slots = _extract_slots(grid, config.min_word_length)
        word_bank = _load_word_bank(config, slots)

        backtracks_remaining = [config.max_backtracks]
        used_words: set[str] = set()
        assignments: Dict[EntrySlot, str] = {}
        if not _fill_slots(grid, slots, word_bank, used_words, assignments, rng, backtracks_remaining):
            raise RuntimeError("Failed to fill grid with the available wordlist.")

        clue_source = None
        if config.database_url or config.wordlist_path is None:
            try:
                clue_source = ClueSource.from_database_url(config.database_url)
            except FileNotFoundError:
                clue_source = None

        across_entries, down_entries = _build_entries(
            grid,
            config.min_word_length,
            clue_source=clue_source,
            difficulty=config.difficulty,
        )

        metadata = {
            "Title": "CrosswordGen Generated Puzzle",
            "Author": "CrosswordGen",
            "Date": date.today().isoformat(),
            "Size": f"{config.rows}x{config.cols}",
        }
        if config.difficulty:
            metadata["Difficulty"] = config.difficulty

        return GeneratedPuzzle(
            grid=grid,
            across_entries=across_entries,
            down_entries=down_entries,
            metadata=metadata,
        )


def _load_word_bank(config: GeneratorConfig, slots: Sequence[EntrySlot]) -> WordBank:
    lengths = sorted({slot.length for slot in slots})
    if config.wordlist_path:
        word_bank = load_words_from_file(config.wordlist_path)
    else:
        word_bank = load_words_from_sqlite(config.database_url, lengths)

    for length in lengths:
        if length not in word_bank.words_by_length:
            raise RuntimeError(f"No candidate words loaded for length {length}.")
    return word_bank


def _generate_block_mask(
    rows: int,
    cols: int,
    min_word_length: int,
    block_density: float,
    enforce_symmetry: bool,
    rng: random.Random,
) -> List[List[bool]]:
    """Place symmetric blocks while preserving connectivity and minimum word length."""
    mask = [[False for _ in range(cols)] for _ in range(rows)]
    target_blocks = int(rows * cols * block_density)

    candidates = [
        (r, c)
        for r in range(rows)
        for c in range(cols)
        if _in_primary_half(rows, cols, r, c, enforce_symmetry)
    ]
    rng.shuffle(candidates)

    blocks = 0
    for row, col in candidates:
        if blocks >= target_blocks:
            break
        if mask[row][col]:
            continue
        partner = _rotational_partner(rows, cols, row, col) if enforce_symmetry else None
        if partner and mask[partner[0]][partner[1]]:
            continue

        _set_mask(mask, row, col, True)
        if partner:
            _set_mask(mask, partner[0], partner[1], True)

        if not _mask_is_valid(mask, min_word_length):
            _set_mask(mask, row, col, False)
            if partner:
                _set_mask(mask, partner[0], partner[1], False)
            continue

        blocks += 1 if partner is None or partner == (row, col) else 2

    return mask


def _in_primary_half(rows: int, cols: int, row: int, col: int, enforce_symmetry: bool) -> bool:
    if not enforce_symmetry:
        return True
    partner = _rotational_partner(rows, cols, row, col)
    return (row, col) <= partner


def _rotational_partner(rows: int, cols: int, row: int, col: int) -> Coordinate:
    return rows - 1 - row, cols - 1 - col


def _set_mask(mask: List[List[bool]], row: int, col: int, value: bool) -> None:
    mask[row][col] = value


def _apply_block_mask(grid: Grid, mask: List[List[bool]]) -> None:
    for r, row in enumerate(mask):
        for c, is_black in enumerate(row):
            if is_black:
                grid.set_black(r, c)


def _mask_is_valid(mask: List[List[bool]], min_word_length: int) -> bool:
    return _mask_has_valid_word_lengths(mask, min_word_length) and _mask_is_connected(mask)


def _mask_has_valid_word_lengths(mask: List[List[bool]], min_word_length: int) -> bool:
    rows = len(mask)
    cols = len(mask[0]) if rows else 0

    for r in range(rows):
        run = 0
        for c in range(cols + 1):
            if c < cols and not mask[r][c]:
                run += 1
            else:
                if 0 < run < min_word_length:
                    return False
                run = 0

    for c in range(cols):
        run = 0
        for r in range(rows + 1):
            if r < rows and not mask[r][c]:
                run += 1
            else:
                if 0 < run < min_word_length:
                    return False
                run = 0

    return True


def _mask_is_connected(mask: List[List[bool]]) -> bool:
    rows = len(mask)
    cols = len(mask[0]) if rows else 0
    start = None
    for r in range(rows):
        for c in range(cols):
            if not mask[r][c]:
                start = (r, c)
                break
        if start:
            break
    if not start:
        return False

    seen = {start}
    stack = [start]
    while stack:
        r, c = stack.pop()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and not mask[nr][nc]:
                if (nr, nc) not in seen:
                    seen.add((nr, nc))
                    stack.append((nr, nc))

    open_cells = sum(1 for r in range(rows) for c in range(cols) if not mask[r][c])
    return len(seen) == open_cells


def _extract_slots(grid: Grid, min_word_length: int) -> List[EntrySlot]:
    """Collect across and down slots eligible for word filling."""
    slots: List[EntrySlot] = []
    for r in range(grid.rows):
        c = 0
        while c < grid.cols:
            cell = grid.get_cell(r, c)
            if cell.is_black:
                c += 1
                continue
            start = c == 0 or grid.get_cell(r, c - 1).is_black
            if start:
                length = 0
                positions: List[Coordinate] = []
                while c + length < grid.cols and not grid.get_cell(r, c + length).is_black:
                    positions.append((r, c + length))
                    length += 1
                if length >= min_word_length:
                    slots.append(
                        EntrySlot("A", r, c, length, tuple(positions))
                    )
            c += 1

    for c in range(grid.cols):
        r = 0
        while r < grid.rows:
            cell = grid.get_cell(r, c)
            if cell.is_black:
                r += 1
                continue
            start = r == 0 or grid.get_cell(r - 1, c).is_black
            if start:
                length = 0
                positions = []
                while r + length < grid.rows and not grid.get_cell(r + length, c).is_black:
                    positions.append((r + length, c))
                    length += 1
                if length >= min_word_length:
                    slots.append(
                        EntrySlot("D", r, c, length, tuple(positions))
                    )
            r += 1
    return slots


def _fill_slots(
    grid: Grid,
    slots: Sequence[EntrySlot],
    word_bank: WordBank,
    used_words: set[str],
    assignments: Dict[EntrySlot, str],
    rng: random.Random,
    backtracks_remaining: List[int],
) -> bool:
    """Backtracking fill with a most-constrained-slot heuristic."""
    if len(assignments) == len(slots):
        return True
    if backtracks_remaining[0] <= 0:
        return False

    slot, candidates = _select_slot(grid, slots, word_bank, used_words, assignments)
    if slot is None:
        return False

    rng.shuffle(candidates)
    for word in candidates:
        if backtracks_remaining[0] <= 0:
            return False
        changed = _place_word(grid, slot, word)
        if changed is None:
            continue
        assignments[slot] = word
        used_words.add(word)
        if _fill_slots(grid, slots, word_bank, used_words, assignments, rng, backtracks_remaining):
            return True
        used_words.remove(word)
        assignments.pop(slot, None)
        _unplace_word(grid, changed)
        backtracks_remaining[0] -= 1

    return False


def _select_slot(
    grid: Grid,
    slots: Sequence[EntrySlot],
    word_bank: WordBank,
    used_words: set[str],
    assignments: Dict[EntrySlot, str],
) -> Tuple[Optional[EntrySlot], List[str]]:
    """Choose the slot with the fewest candidate words under current constraints."""
    best_slot: Optional[EntrySlot] = None
    best_candidates: List[str] = []
    best_key = None

    for slot in slots:
        if slot in assignments:
            continue
        pattern = _slot_pattern(grid, slot)
        candidates = [w for w in word_bank.match(pattern) if w not in used_words]
        unknown = pattern.count(".") + pattern.count("?")
        key = (len(candidates), unknown)
        if best_key is None or key < best_key:
            best_key = key
            best_slot = slot
            best_candidates = candidates
        if best_key == (0, 0):
            break

    return best_slot, best_candidates


def _slot_pattern(grid: Grid, slot: EntrySlot) -> str:
    letters: List[str] = []
    for row, col in slot.positions:
        letter = grid.get_letter(row, col)
        letters.append(letter.upper() if letter else ".")
    return "".join(letters)


def _place_word(grid: Grid, slot: EntrySlot, word: str) -> Optional[List[Tuple[Coordinate, Optional[str]]]]:
    if len(word) != slot.length:
        return None
    changes: List[Tuple[Coordinate, Optional[str]]] = []
    for (row, col), ch in zip(slot.positions, word):
        existing = grid.get_letter(row, col)
        if existing is not None and existing.upper() != ch:
            return None
        if existing is None:
            grid.set_letter(row, col, ch)
            changes.append(((row, col), None))
    return changes


def _unplace_word(grid: Grid, changes: List[Tuple[Coordinate, Optional[str]]]) -> None:
    for (row, col), previous in changes:
        if previous is None:
            grid.clear_letter(row, col)
        else:
            grid.set_letter(row, col, previous)


def _build_entries(
    grid: Grid,
    min_word_length: int,
    clue_source: Optional[ClueSource],
    difficulty: Optional[str],
) -> Tuple[List[Entry], List[Entry]]:
    across_entries: List[Entry] = []
    down_entries: List[Entry] = []
    number = 1
    for r in range(grid.rows):
        for c in range(grid.cols):
            cell = grid.get_cell(r, c)
            if cell.is_black:
                continue
            starts_across = (c == 0 or grid.get_cell(r, c - 1).is_black)
            starts_down = (r == 0 or grid.get_cell(r - 1, c).is_black)
            if starts_across or starts_down:
                if starts_across:
                    answer = _collect_answer(grid, r, c, 0, 1)
                    if len(answer) >= min_word_length:
                        across_entries.append(
                            Entry(
                                number=number,
                                direction="A",
                                row=r,
                                col=c,
                                answer=answer,
                                clue=_lookup_clue(clue_source, answer, difficulty),
                            )
                        )
                if starts_down:
                    answer = _collect_answer(grid, r, c, 1, 0)
                    if len(answer) >= min_word_length:
                        down_entries.append(
                            Entry(
                                number=number,
                                direction="D",
                                row=r,
                                col=c,
                                answer=answer,
                                clue=_lookup_clue(clue_source, answer, difficulty),
                            )
                        )
                number += 1
    return across_entries, down_entries


def _collect_answer(grid: Grid, row: int, col: int, dr: int, dc: int) -> str:
    letters: List[str] = []
    r, c = row, col
    while grid.in_bounds(r, c) and not grid.get_cell(r, c).is_black:
        letter = grid.get_letter(r, c)
        letters.append(letter or ".")
        r += dr
        c += dc
    return "".join(letters)


def _lookup_clue(clue_source: Optional[ClueSource], answer: str, difficulty: Optional[str]) -> str:
    if clue_source is None:
        return ""
    clue = clue_source.get_clue(answer, difficulty=difficulty)
    return clue or ""
