from __future__ import annotations

import argparse
import json
from pathlib import Path

from crosswordgen.core.fill_engine import FillEngine, FillConfig
from crosswordgen.quality.metrics import estimate_puzzle_quality


def main() -> None:
    parser = argparse.ArgumentParser(description="Crossword Generator CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    generate_parser = subparsers.add_parser("generate", help="Generate a crossword puzzle")
    generate_parser.add_argument("--size", type=str, default="15x15", help="Grid size, e.g. 15x15")
    generate_parser.add_argument("--output", type=str, default="puzzle.json", help="Output JSON file")

    args = parser.parse_args()

    if args.command == "generate":
        rows_str, cols_str = args.size.lower().split("x")
        rows, cols = int(rows_str), int(cols_str)

        engine = FillEngine()
        config = FillConfig(rows=rows, cols=cols)
        grid = engine.fill_grid(config, candidate_words=[])

        report = estimate_puzzle_quality(grid)

        puzzle_data = {
            "rows": rows,
            "cols": cols,
            "grid": grid.as_text(),
            "quality_report": {
                "grid_size": report.grid_size,
                "black_square_count": report.black_square_count,
                "estimated_average_entry_quality": report.estimated_average_entry_quality,
                "notes": report.notes,
            },
        }

        out_path = Path(args.output)
        out_path.write_text(json.dumps(puzzle_data, indent=2), encoding="utf-8")
        print(f"Puzzle written to {out_path}")


if __name__ == "__main__":  # pragma: no cover
    main()
