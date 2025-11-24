from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Sequence

from .grid import Grid


@dataclass
class FillConfig:
    rows: int
    cols: int
    seed: Optional[int] = None
    min_word_length: int = 3
    enforce_symmetry: bool = True


class FillEngine:
    """Placeholder fill engine.

    This class will evolve into a constraint-based engine that fills the grid
    using a wordlist and quality metrics. For now, it only constructs an empty
    grid according to the configuration.
    """

    def __init__(self) -> None:
        # In the future, we may inject repositories or configuration here.
        pass

    def generate_empty_grid(self, config: FillConfig) -> Grid:
        """Return an empty grid that satisfies basic structural constraints.

        For now, this just allocates the grid without placing any blocks or fill.
        """
        grid = Grid(config.rows, config.cols)
        # Symmetry and block placement will be handled here later.
        return grid

    def fill_grid(
        self,
        config: FillConfig,
        candidate_words: Sequence[str],
    ) -> Grid:
        """Stub method for filling a grid.

        Currently returns an empty grid. Later, this will:
        - Place theme entries.
        - Perform backtracking search over candidate words.
        - Use heuristics and quality metrics to guide search.
        """
        grid = self.generate_empty_grid(config)
        # TODO: implement real fill logic
        return grid
