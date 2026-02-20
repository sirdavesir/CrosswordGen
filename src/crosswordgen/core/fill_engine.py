from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .generator import CrosswordGenerator, GeneratorConfig, GeneratedPuzzle
from .grid import Grid


@dataclass
class FillConfig:
    rows: int
    cols: int
    seed: Optional[int] = None
    min_word_length: int = 3
    enforce_symmetry: bool = True
    block_density: float = 0.17
    max_backtracks: int = 15000


class FillEngine:
    """Facade for generating crossword grids."""

    def generate_empty_grid(self, config: FillConfig) -> Grid:
        grid = Grid(config.rows, config.cols)
        return grid

    def fill_grid(self, config: FillConfig, wordlist_path: Optional[str] = None,
                  database_url: Optional[str] = None,
                  difficulty: Optional[str] = None) -> GeneratedPuzzle:
        generator = CrosswordGenerator()
        gen_config = GeneratorConfig(
            rows=config.rows,
            cols=config.cols,
            seed=config.seed,
            min_word_length=config.min_word_length,
            enforce_symmetry=config.enforce_symmetry,
            block_density=config.block_density,
            max_backtracks=config.max_backtracks,
            difficulty=difficulty,
            wordlist_path=wordlist_path,
            database_url=database_url,
        )
        return generator.generate(gen_config)
