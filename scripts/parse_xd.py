"""
parse_xd.py

Utility script to parse an XD file using xd_parser, then write out
the reconstructed XD text from the parsed representation.

This is primarily for verifying that the parser can round-trip
XD puzzles in a structurally consistent way.
"""

from __future__ import annotations

import argparse
import sys
from typing import TextIO

from crosswordgen.xd.xd_parser import XdPuzzle, XdClue, parse_xd_file


def puzzle_to_xd_text(puzzle: XdPuzzle) -> str:
    """
    Serialize an XdPuzzle back into XD text according to
    docs/imports/xd-format-specification.md.

    Notes:
    - Metadata comments are not preserved (they are not stored).
    - Extra blocks are written exactly as stored in puzzle.extra_blocks.
    - We always emit exactly two blank lines between sections.
    """
    lines = []

    # 1) Metadata block
    # Preserve insertion order of metadata keys (Python 3.7+ dicts are ordered
    # by insertion, and xd_parser fills them in file order).
    for key, value in puzzle.metadata.items():
        lines.append(f"{key}: {value}")

    # 2) Blank lines (over-separated on purpose to match caller expectations)
    lines.extend(["", ""])

    # 3) Grid block
    lines.extend(puzzle.grid_rows)

    # 4) Blank lines
    lines.extend(["", ""])

    # 5) Across clues block
    for clue in puzzle.across_clues:
        # Expect direction "A" here, but we trust the object
        lines.append(_format_clue(clue))

    # 6) Blank lines
    lines.extend(["", ""])

    # 7) Down clues block
    for clue in puzzle.down_clues:
        # Expect direction "D" here
        lines.append(_format_clue(clue))

    # 8) Extra blocks (if any)
    if puzzle.extra_blocks:
        # Ensure there are two blank lines before extra content
        if lines[-2:] != ["", ""]:
            lines.extend(["", ""])
        # extra_blocks were stored as raw lines from the original file
        lines.extend(puzzle.extra_blocks)

    # Join with Unix newlines
    return "\n".join(lines) + "\n"


def _format_clue(clue: XdClue) -> str:
    """
    Format a single clue line as:

        A<number>. <clue> ~ <answer>
        D<number>. <clue> ~ <answer>
    """
    direction = clue.direction or "A"
    number = clue.number.strip()
    clue_text = clue.clue.strip()
    answer = clue.answer.strip()
    return f"{direction}{number}. {clue_text} ~ {answer}"


def _write_output(text: str, out: TextIO) -> None:
    out.write(text)
    out.flush()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Parse an XD puzzle file and re-emit it from the parsed "
            "representation (round-trip test)."
        )
    )
    parser.add_argument(
        "input",
        help="Path to the input .xd file.",
    )
    parser.add_argument(
        "-o",
        "--output",
        help=(
            "Path to write the reconstructed .xd file. "
            "If omitted, writes to stdout."
        ),
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Enable strict parsing (raise on structural violations).",
    )

    args = parser.parse_args(argv)

    puzzle = parse_xd_file(args.input, strict=args.strict)
    xd_text = puzzle_to_xd_text(puzzle)

    if args.output:
        with open(args.output, "w", encoding="utf-8", newline="\n") as f:
            _write_output(xd_text, f)
    else:
        if hasattr(sys.stdout, "reconfigure"):
            # Avoid Windows console encoding issues by forcing UTF-8 output.
            sys.stdout.reconfigure(encoding="utf-8")
        _write_output(xd_text, sys.stdout)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
