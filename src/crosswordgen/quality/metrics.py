from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from crosswordgen.core.grid import Grid


@dataclass
class PuzzleQualityReport:
    grid_size: str
    black_square_count: int
    estimated_average_entry_quality: float
    notes: List[str]


def estimate_puzzle_quality(grid: Grid) -> PuzzleQualityReport:
    """Very rough placeholder quality estimator.

    In the future this will incorporate:
    - Entry-level quality scores from the wordlist.
    - Penalties for structural issues and undesirable patterns.
    """
    black_square_count = 0
    for row in grid.cells():
        for cell in row:
            if cell.is_black:
                black_square_count += 1

    # Placeholder: just return a neutral quality score.
    return PuzzleQualityReport(
        grid_size=f"{grid.rows}x{grid.cols}",
        black_square_count=black_square_count,
        estimated_average_entry_quality=0.5,
        notes=["Quality metrics not yet implemented."],
    )
