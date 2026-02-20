from __future__ import annotations

import argparse
import sys
from pathlib import Path

from crosswordgen.core.fill_engine import FillConfig, FillEngine
from crosswordgen.core.generator import GeneratedPuzzle
from crosswordgen.xd.xd_parser import XdClue, XdPuzzle
from crosswordgen.xd.xd_writer import puzzle_to_xd_text


def _to_xd_puzzle(puzzle: GeneratedPuzzle) -> XdPuzzle:
    grid_rows = []
    for row in puzzle.grid.cells():
        row_chars = []
        for cell in row:
            if cell.is_black:
                row_chars.append("#")
            else:
                row_chars.append(cell.letter or ".")
        grid_rows.append("".join(row_chars))

    across_clues = [
        XdClue(
            direction="A",
            number=str(entry.number),
            clue=entry.clue,
            answer=entry.answer,
        )
        for entry in puzzle.across_entries
    ]
    down_clues = [
        XdClue(
            direction="D",
            number=str(entry.number),
            clue=entry.clue,
            answer=entry.answer,
        )
        for entry in puzzle.down_entries
    ]

    return XdPuzzle(
        metadata=puzzle.metadata,
        grid_rows=grid_rows,
        across_clues=across_clues,
        down_clues=down_clues,
        extra_blocks=[],
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Crossword Generator CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    generate_parser = subparsers.add_parser("generate", help="Generate a crossword puzzle")
    generate_parser.add_argument("--size", type=str, default="15x15", help="Grid size, e.g. 15x15")
    generate_parser.add_argument("--output", type=str, default="puzzle.xd", help="Output XD file")
    generate_parser.add_argument("--difficulty", type=str, choices=["easy", "medium", "hard"], default=None)
    generate_parser.add_argument("--seed", type=int, default=None)
    generate_parser.add_argument("--wordlist", type=str, default=None, help="Path to a wordlist file")
    generate_parser.add_argument("--database-url", type=str, default=None, help="Database URL for word/clue lookup")
    generate_parser.add_argument("--block-density", type=float, default=0.17, help="Fraction of black squares")
    generate_parser.add_argument("--max-backtracks", type=int, default=15000)
    generate_parser.add_argument("--min-word-length", type=int, default=3)
    generate_parser.add_argument("--no-symmetry", action="store_true", help="Disable 180-degree block symmetry")

    args = parser.parse_args()

    if args.command == "generate":
        rows_str, cols_str = args.size.lower().split("x")
        rows, cols = int(rows_str), int(cols_str)

        engine = FillEngine()
        config = FillConfig(
            rows=rows,
            cols=cols,
            seed=args.seed,
            min_word_length=args.min_word_length,
            enforce_symmetry=not args.no_symmetry,
            block_density=args.block_density,
            max_backtracks=args.max_backtracks,
        )
        puzzle = engine.fill_grid(
            config,
            wordlist_path=args.wordlist,
            database_url=args.database_url,
            difficulty=args.difficulty,
        )

        xd_puzzle = _to_xd_puzzle(puzzle)
        xd_text = puzzle_to_xd_text(xd_puzzle, blank_lines=2)

        out_path = Path(args.output)
        out_path.write_text(xd_text, encoding="utf-8", newline="\n")
        print(f"Puzzle written to {out_path}")


if __name__ == "__main__":  # pragma: no cover
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
