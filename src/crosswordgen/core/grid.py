from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Tuple


@dataclass
class Cell:
    row: int
    col: int
    letter: Optional[str] = None  # None for empty, '#' for black
    is_black: bool = False

    def __post_init__(self) -> None:
        if self.is_black:
            self.letter = None


class Grid:
    """Represents a crossword grid.

    This is intentionally simple for now and will evolve as we add numbering,
    symmetry helpers, and validation.
    """

    def __init__(self, rows: int, cols: int) -> None:
        self.rows = rows
        self.cols = cols
        self._cells: List[List[Cell]] = [
            [Cell(r, c) for c in range(cols)] for r in range(rows)
        ]

    def cells(self) -> List[List[Cell]]:
        return self._cells

    def in_bounds(self, row: int, col: int) -> bool:
        return 0 <= row < self.rows and 0 <= col < self.cols

    def set_black(self, row: int, col: int) -> None:
        if not self.in_bounds(row, col):
            raise IndexError("Cell out of bounds")
        cell = self._cells[row][col]
        cell.is_black = True
        cell.letter = None

    def set_letter(self, row: int, col: int, letter: str) -> None:
        if not self.in_bounds(row, col):
            raise IndexError("Cell out of bounds")
        cell = self._cells[row][col]
        if cell.is_black:
            raise ValueError("Cannot place a letter in a black cell")
        if len(letter) != 1:
            raise ValueError("Letter must be a single character")
        cell.letter = letter.upper()

    def get_letter(self, row: int, col: int) -> Optional[str]:
        if not self.in_bounds(row, col):
            raise IndexError("Cell out of bounds")
        return self._cells[row][col].letter

    def as_text(self) -> List[str]:
        """Return a simple text representation (for debugging)."""
        lines: List[str] = []
        for row in self._cells:
            line_chars = []
            for cell in row:
                if cell.is_black:
                    line_chars.append("#")
                else:
                    line_chars.append(cell.letter or ".")
            lines.append("".join(line_chars))
        return lines

    def __repr__(self) -> str:  # pragma: no cover - debug only
        return "\n".join(self.as_text())
