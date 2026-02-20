from __future__ import annotations

from dataclasses import dataclass
from typing import List

from crosswordgen.core.grid import Grid


@dataclass
class PuzzleQualityReport:
    grid_size: str
    black_square_count: int
    estimated_average_entry_quality: float
    notes: List[str]


def estimate_puzzle_quality(grid: Grid) -> PuzzleQualityReport:
    black_square_count = 0
    for row in grid.cells():
        for cell in row:
            if cell.is_black:
                black_square_count += 1

    return PuzzleQualityReport(
        grid_size=f"{grid.rows}x{grid.cols}",
        black_square_count=black_square_count,
        estimated_average_entry_quality=0.5,
        notes=["Quality metrics not yet implemented."],
    )
