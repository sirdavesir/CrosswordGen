"""
xd_parser.py

Parser for the CrosswordGen XD puzzle format.

See docs/imports/xd-format-specification.md for the formal spec.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------


@dataclass
class XdClue:
    """One across/down clue from an XD file."""

    direction: str  # "A" or "D"
    number: str     # clue number as text, e.g. "1", "14"
    clue: str       # clue text (normalized, stripped)
    answer: str     # raw answer text, case preserved


@dataclass
class XdPuzzle:
    """In-memory representation of one XD puzzle."""

    metadata: Dict[str, str]             # raw metadata key/value pairs
    grid_rows: List[str]                 # raw grid rows as strings
    across_clues: List[XdClue]           # across clues in file order
    down_clues: List[XdClue]             # down clues in file order
    extra_blocks: List[str] = field(default_factory=list)  # trailing text

    @property
    def rows(self) -> int:
        return len(self.grid_rows)

    @property
    def cols(self) -> int:
        return len(self.grid_rows[0]) if self.grid_rows else 0

    @property
    def rebus_map(self) -> Dict[str, str]:
        """Parse the Rebus metadata (if present) into a mapping digit -> text."""
        rebus_str = self.metadata.get("Rebus")
        if not rebus_str:
            return {}
        mapping: Dict[str, str] = {}
        parts = rebus_str.split(",")
        for part in parts:
            part = part.strip()
            if not part:
                continue
            if "=" not in part:
                continue
            left, right = part.split("=", 1)
            left = left.strip()
            right = right.strip()
            if left and right and left.isdigit():
                mapping[left] = right
        return mapping


# ---------------------------------------------------------------------------
# Exceptions
# ---------------------------------------------------------------------------


class XdParseError(Exception):
    """Raised when an XD file cannot be parsed in strict mode."""


# ---------------------------------------------------------------------------
# Core parsing logic
# ---------------------------------------------------------------------------


def parse_xd_file(path: str, strict: bool = False) -> XdPuzzle:
    """Parse an XD file from disk into an XdPuzzle."""
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    return parse_xd_text(text, strict=strict, source_name=path)


def parse_xd_text(
    text: str,
    strict: bool = False,
    source_name: Optional[str] = None,
) -> XdPuzzle:
    """
    Parse XD file contents (as a single string) into an XdPuzzle.

    :param text: Full contents of an .xd file.
    :param strict: If True, raise XdParseError on structural violations.
                   If False, try to be as forgiving as possible while
                   still returning a usable object.
    :param source_name: Optional, used only in error messages.
    """
    lines = text.splitlines()

    # Normalize: keep original lines, but treat whitespace-only lines as blank.
    def is_blank(line: str) -> bool:
        return line.strip() == ""

    def is_comment(line: str) -> bool:
        stripped = line.lstrip()
        return stripped.startswith("#") and not stripped.startswith("#XD")  # allow "#XD" if present

    # States
    IN_METADATA = "metadata"
    IN_GRID = "grid"
    IN_ACROSS = "across"
    IN_DOWN = "down"
    IN_EXTRA = "extra"

    state = IN_METADATA

    metadata: Dict[str, str] = {}
    grid_rows: List[str] = []
    across_clues: List[XdClue] = []
    down_clues: List[XdClue] = []
    extra_blocks: List[str] = []

    # Internal helpers -------------------------------------------------------

    def parse_metadata_line(raw: str) -> None:
        if is_comment(raw):
            return
        stripped = raw.strip()
        if not stripped:
            return
        # Expect "<key>: <value>"
        if ":" not in stripped:
            if strict:
                raise XdParseError(f"Invalid metadata line: {raw!r}")
            # lenient: ignore
            return
        key, value = stripped.split(":", 1)
        key = key.strip()
        value = value.strip()
        if not key:
            if strict:
                raise XdParseError(f"Empty metadata key in line: {raw!r}")
            return
        metadata[key] = value

    def parse_grid_line(raw: str) -> None:
        line = raw.rstrip("\n\r")
        if not line:
            # should be handled by blank line check before calling
            return
        # Basic validation
        allowed_extra = set("#.?")
        if any(
            not (ch.isalpha() or ch.isdigit() or ch in allowed_extra)
            for ch in line
        ):
            if strict:
                raise XdParseError(f"Invalid character in grid line: {raw!r}")
            # lenient: keep as-is
        grid_rows.append(line)

    def parse_clue_line(raw: str) -> Optional[XdClue]:
        """
        Parse a single clue line of the form:
            A<number>. <clue> ~ <answer>
        or
            D<number>. <clue> ~ <answer>

        Returns XdClue or None if the line is not a clue line.
        """
        if is_comment(raw):
            return None
        stripped = raw.strip()
        if not stripped:
            return None

        # Must start with A or D
        if not (stripped.startswith("A") or stripped.startswith("D")):
            return None

        direction = stripped[0]
        if direction not in ("A", "D"):
            return None

        # Expect "<direction><number>. " prefix
        rest = stripped[1:]
        # Find the '.', which terminates the number
        dot_index = rest.find(".")
        if dot_index <= 0:
            if strict:
                raise XdParseError(f"Malformed clue number in line: {raw!r}")
            return None

        number = rest[:dot_index].strip()
        after_dot = rest[dot_index + 1 :].lstrip()
        if not number:
            if strict:
                raise XdParseError(f"Empty clue number in line: {raw!r}")
            return None

        # Split on the last "~" to separate clue text from answer.
        tilde_index = after_dot.rfind("~")
        if tilde_index < 0:
            if strict:
                raise XdParseError(f"Missing '~' in clue line: {raw!r}")
            return None

        clue_text = after_dot[:tilde_index].rstrip()
        answer_part = after_dot[tilde_index + 1 :].strip()

        if not answer_part:
            if strict:
                raise XdParseError(f"Missing answer in clue line: {raw!r}")
            return None

        # Normalize whitespace (clue text can be empty)
        clue_text = clue_text.strip()
        answer = answer_part.strip()

        # In strict mode we can enforce Aƒ?"Z only.
        if strict and not answer.isalpha():
            raise XdParseError(f"Non-alphabetic answer in clue line: {raw!r}")


        return XdClue(
            direction=direction,
            number=number,
            clue=clue_text,
            answer=answer,
        )

    # Main state machine -----------------------------------------------------

    # First, consume metadata until a blank line
    i = 0
    n = len(lines)

    # Metadata
    while i < n:
        line = lines[i]
        if is_blank(line):
            i += 1
            break  # end of metadata block
        parse_metadata_line(line)
        i += 1

    # Grid
    # Grid continues until we hit a blank line *after* we've started the grid.
    grid_started = False
    while i < n:
        line = lines[i]

        if is_blank(line):
            if not grid_started:
                # Skip leading blank lines between metadata and first grid row
                i += 1
                continue
            # We've already started grid rows; a blank now ends the grid block
            i += 1
            break

        # Non-blank line: treat as grid row
        parse_grid_line(line)
        grid_started = True
        i += 1

    if not grid_rows:
        msg = f"No grid rows found in XD file {source_name or ''!r}"
        if strict:
            raise XdParseError(msg)
        # lenient: continue with empty grid

    # Clues (across/down inferred from the line itself; blank lines not required).
    while i < n:
        line = lines[i]

        if is_blank(line):
            i += 1
            continue

        clue = parse_clue_line(line)
        if clue is not None:
            if clue.direction == "A":
                across_clues.append(clue)
            else:
                down_clues.append(clue)
        else:
            if strict:
                raise XdParseError(f"Unexpected line in clue block: {line!r}")
            extra_blocks.append(line)
        i += 1

    # Optional: basic structural checks (not too aggressive in lenient mode)
    if strict:
        if not across_clues:
            raise XdParseError("No across clues parsed.")
        if not down_clues:
            raise XdParseError("No down clues parsed.")
        if grid_rows:
            row_len = len(grid_rows[0])
            if any(len(r) != row_len for r in grid_rows):
                raise XdParseError("Grid rows have inconsistent lengths.")

    return XdPuzzle(
        metadata=metadata,
        grid_rows=grid_rows,
        across_clues=across_clues,
        down_clues=down_clues,
        extra_blocks=extra_blocks,
    )
