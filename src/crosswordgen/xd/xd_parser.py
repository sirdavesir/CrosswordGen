"""
xd_parser.py

Parser for the CrosswordGen XD puzzle format.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class XdClue:
    """One across/down clue from an XD file."""

    direction: str
    number: str
    clue: str
    answer: str  # raw answer text, case preserved


@dataclass
class XdPuzzle:
    """In-memory representation of one XD puzzle."""

    metadata: Dict[str, str]
    grid_rows: List[str]
    across_clues: List[XdClue]
    down_clues: List[XdClue]
    extra_blocks: List[str] = field(default_factory=list)

    @property
    def rows(self) -> int:
        return len(self.grid_rows)

    @property
    def cols(self) -> int:
        return len(self.grid_rows[0]) if self.grid_rows else 0

    @property
    def rebus_map(self) -> Dict[str, str]:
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


class XdParseError(Exception):
    """Raised when an XD file cannot be parsed in strict mode."""


def parse_xd_file(path: str, strict: bool = False) -> XdPuzzle:
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    return parse_xd_text(text, strict=strict, source_name=path)


def parse_xd_text(
    text: str,
    strict: bool = False,
    source_name: Optional[str] = None,
) -> XdPuzzle:
    lines = text.splitlines()

    def is_blank(line: str) -> bool:
        return line.strip() == ""

    def is_comment(line: str) -> bool:
        stripped = line.lstrip()
        return stripped.startswith("#") and not stripped.startswith("#XD")

    metadata: Dict[str, str] = {}
    grid_rows: List[str] = []
    across_clues: List[XdClue] = []
    down_clues: List[XdClue] = []
    extra_blocks: List[str] = []

    def parse_metadata_line(raw: str) -> None:
        if is_comment(raw):
            return
        stripped = raw.strip()
        if not stripped:
            return
        if ":" not in stripped:
            if strict:
                raise XdParseError(f"Invalid metadata line: {raw!r}")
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
            return
        allowed_extra = set("#.?")
        if any(
            not (ch.isalpha() or ch.isdigit() or ch in allowed_extra)
            for ch in line
        ):
            if strict:
                raise XdParseError(f"Invalid character in grid line: {raw!r}")
        grid_rows.append(line)

    def parse_clue_line(raw: str) -> Optional[XdClue]:
        if is_comment(raw):
            return None
        stripped = raw.strip()
        if not stripped:
            return None
        if not (stripped.startswith("A") or stripped.startswith("D")):
            return None

        direction = stripped[0]
        if direction not in ("A", "D"):
            return None

        rest = stripped[1:]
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

        clue_text = clue_text.strip()
        answer = answer_part.strip()

        if strict and not answer.isalpha():
            raise XdParseError(f"Non-alphabetic answer in clue line: {raw!r}")

        return XdClue(
            direction=direction,
            number=number,
            clue=clue_text,
            answer=answer,
        )

    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        if is_blank(line):
            i += 1
            break
        parse_metadata_line(line)
        i += 1

    grid_started = False
    while i < n:
        line = lines[i]
        if is_blank(line):
            if not grid_started:
                i += 1
                continue
            i += 1
            break
        parse_grid_line(line)
        grid_started = True
        i += 1

    if not grid_rows:
        msg = f"No grid rows found in XD file {source_name or ''!r}"
        if strict:
            raise XdParseError(msg)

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
