from __future__ import annotations

from typing import List

from .xd_parser import XdClue, XdPuzzle


def puzzle_to_xd_text(puzzle: XdPuzzle, blank_lines: int = 2) -> str:
    """Serialize an XdPuzzle back into XD text."""
    lines: List[str] = []

    for key, value in puzzle.metadata.items():
        lines.append(f"{key}: {value}")

    lines.extend([""] * blank_lines)
    lines.extend(puzzle.grid_rows)
    lines.extend([""] * blank_lines)

    for clue in puzzle.across_clues:
        lines.append(_format_clue(clue))

    lines.extend([""] * blank_lines)

    for clue in puzzle.down_clues:
        lines.append(_format_clue(clue))

    if puzzle.extra_blocks:
        if lines[-blank_lines:] != [""] * blank_lines:
            lines.extend([""] * blank_lines)
        lines.extend(puzzle.extra_blocks)

    return "\n".join(lines) + "\n"


def _format_clue(clue: XdClue) -> str:
    direction = clue.direction or "A"
    number = clue.number.strip()
    clue_text = clue.clue.strip()
    answer = clue.answer.strip()
    return f"{direction}{number}. {clue_text} ~ {answer}"
