from __future__ import annotations

from datetime import datetime, date
from typing import Optional

from sqlalchemy import (
    String,
    Integer,
    Float,
    Text,
    Date,
    DateTime,
    ForeignKey,
    Boolean,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base class for all ORM models."""


# -------------------------------------------------------------------------
# Source: external data sources (SCOWL, custom lists, etc.)
# -------------------------------------------------------------------------


class Source(Base):
    __tablename__ = "sources"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    version: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    license: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    import_date: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow
    )
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    source_entries: Mapped[list["SourceEntry"]] = relationship(
        back_populates="source", cascade="all, delete-orphan"
    )
    clues: Mapped[list["Clue"]] = relationship(
        back_populates="source", cascade="all, delete-orphan"
    )


# -------------------------------------------------------------------------
# SourceEntry: raw entries from upstream lists (SCOWL rows, etc.)
# -------------------------------------------------------------------------


class SourceEntry(Base):
    """Raw lexical record from a specific source.

    Example: one row from SCOWL's scowl_v0 view.

    - raw_word: original word as provided by the source.
    - answer: normalized crossword-ready form (uppercase, stripped punctuation, etc.).
    - length: length of `answer`.
    """

    __tablename__ = "source_entries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    source_id: Mapped[int] = mapped_column(ForeignKey("sources.id"), index=True)
    source: Mapped[Source] = relationship(back_populates="source_entries")

    # As provided by the source
    raw_word: Mapped[str] = mapped_column(String(256), index=True)
    # Normalized for crossword use (uppercase, stripped punctuation, etc.)
    answer: Mapped[Optional[str]] = mapped_column(String(256), index=True)
    length: Mapped[Optional[int]] = mapped_column(Integer, index=True)

    # SCOWL-style metadata (optional; may be null for other sources)
    size: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    region: Mapped[Optional[str]] = mapped_column(String(16), nullable=True)
    tag: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    usage_note: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    base_pos: Mapped[Optional[str]] = mapped_column(String(16), nullable=True)
    pos: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    pos_category: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    pos_class: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    spelling: Mapped[Optional[str]] = mapped_column(String(8), nullable=True)
    variant_level: Mapped[Optional[str]] = mapped_column(String(8), nullable=True)
    legacy_level: Mapped[Optional[str]] = mapped_column(String(8), nullable=True)

    raw_metadata_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Optional link to canonical lexical entry
    lexical_entry_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("lexical_entries.id"), nullable=True, index=True
    )
    lexical_entry: Mapped[Optional["LexicalEntry"]] = relationship(
        back_populates="source_entries"
    )


# -------------------------------------------------------------------------
# LexicalEntry: canonical crossword-ready answer
# -------------------------------------------------------------------------


class LexicalEntry(Base):
    __tablename__ = "lexical_entries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    # Crossword-ready answer form (A–Z only, typically; spaces/punct removed)
    answer: Mapped[str] = mapped_column(String(256), unique=True, index=True)
    length: Mapped[int] = mapped_column(Integer, index=True)
    language: Mapped[str] = mapped_column(String(16), default="en", index=True)

    # Frequency and quality-ish metrics (simple for now; can be refined later)
    frequency_score: Mapped[Optional[float]] = mapped_column(
        Float, nullable=True, index=True
    )
    quality_score: Mapped[Optional[float]] = mapped_column(
        Float, nullable=True, index=True
    )

    # Optional rough POS; low-priority metadata
    base_pos: Mapped[Optional[str]] = mapped_column(String(16), nullable=True)

    # Tags: stored as a simple delimited string (e.g. comma-separated) for v0.
    # Example contents: "proper_name,region:GB,vulgar-3"
    tags: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    source_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    primary_source_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("sources.id"), nullable=True
    )
    primary_source: Mapped[Optional[Source]] = relationship()

    source_entries: Mapped[list[SourceEntry]] = relationship(
        back_populates="lexical_entry"
    )
    clues: Mapped[list["Clue"]] = relationship(
        back_populates="lexical_entry", cascade="all, delete-orphan"
    )
    puzzle_entries: Mapped[list["PuzzleEntry"]] = relationship(
        back_populates="lexical_entry"
    )


# -------------------------------------------------------------------------
# Clue: answer-specific clues with tags and difficulty
# -------------------------------------------------------------------------


class Clue(Base):
    __tablename__ = "clues"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    # Normalized answer this clue belongs to
    answer: Mapped[str] = mapped_column(String(256), index=True)

    lexical_entry_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("lexical_entries.id"), nullable=True, index=True
    )
    lexical_entry: Mapped[Optional["LexicalEntry"]] = relationship(
        back_populates="clues"
    )

    clue_text: Mapped[str] = mapped_column(Text)
    language: Mapped[str] = mapped_column(String(16), default="en", index=True)

    # Difficulty metadata
    difficulty_label: Mapped[Optional[str]] = mapped_column(
        String(32), nullable=True, index=True
    )
    difficulty_score: Mapped[Optional[float]] = mapped_column(
        Float, nullable=True, index=True
    )

    # Tags: free-form string list encoded as a delimited string for v0
    tags: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Provenance
    source_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("sources.id"), nullable=True, index=True
    )
    source: Mapped[Optional[Source]] = relationship(back_populates="clues")

    source_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    author: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)

    # Puzzle-specific linkage (via PuzzleClue)
    puzzle_clues: Mapped[list["PuzzleClue"]] = relationship(
        back_populates="clue"
    )


# -------------------------------------------------------------------------
# Puzzle: generated or authored puzzle and its grid
# -------------------------------------------------------------------------


class Puzzle(Base):
    __tablename__ = "puzzles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    title: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)
    rows: Mapped[int] = mapped_column(Integer)
    cols: Mapped[int] = mapped_column(Integer)
    difficulty_label: Mapped[Optional[str]] = mapped_column(
        String(32), nullable=True, index=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, index=True
    )
    author: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    source_context: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Grid stored as JSON or other serialized structure (implementation-defined)
    grid_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Circled cells: encoded as "r,c;r,c;..." using 0-based coords; NULL means none.
    circled_cells: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    black_square_count: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True
    )
    entry_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    quality_score: Mapped[Optional[float]] = mapped_column(
        Float, nullable=True, index=True
    )
    theme_description: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True
    )

    puzzle_entries: Mapped[list["PuzzleEntry"]] = relationship(
        back_populates="puzzle", cascade="all, delete-orphan"
    )


# -------------------------------------------------------------------------
# PuzzleEntry: one across/down answer in a puzzle
# -------------------------------------------------------------------------


class PuzzleEntry(Base):
    __tablename__ = "puzzle_entries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    puzzle_id: Mapped[int] = mapped_column(ForeignKey("puzzles.id"), index=True)
    puzzle: Mapped[Puzzle] = relationship(back_populates="puzzle_entries")

    number: Mapped[int] = mapped_column(Integer, index=True)
    direction: Mapped[str] = mapped_column(String(8), index=True)  # "across" or "down"

    row: Mapped[int] = mapped_column(Integer)
    col: Mapped[int] = mapped_column(Integer)
    length: Mapped[int] = mapped_column(Integer)

    answer: Mapped[str] = mapped_column(String(256), index=True)

    lexical_entry_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("lexical_entries.id"), nullable=True, index=True
    )
    lexical_entry: Mapped[Optional["LexicalEntry"]] = relationship(
        back_populates="puzzle_entries"
    )

    is_theme_entry: Mapped[bool] = mapped_column(Boolean, default=False)
    # JSON or delimited flags; flexible for v0
    flags: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    puzzle_clue: Mapped[Optional["PuzzleClue"]] = relationship(
        back_populates="puzzle_entry", uselist=False
    )


# -------------------------------------------------------------------------
# PuzzleClue: the specific clue text used in a puzzle for an entry
# -------------------------------------------------------------------------


class PuzzleClue(Base):
    __tablename__ = "puzzle_clues"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    puzzle_entry_id: Mapped[int] = mapped_column(
        ForeignKey("puzzle_entries.id"), index=True
    )
    puzzle_entry: Mapped[PuzzleEntry] = relationship(
        back_populates="puzzle_clue"
    )

    # Optional link back to a reusable Clue record
    clue_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("clues.id"), nullable=True, index=True
    )
    clue: Mapped[Optional["Clue"]] = relationship(back_populates="puzzle_clues")

    clue_text: Mapped[str] = mapped_column(Text)
    difficulty_label: Mapped[Optional[str]] = mapped_column(
        String(32), nullable=True, index=True
    )
