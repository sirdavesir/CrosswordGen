from __future__ import annotations

from datetime import datetime, date
from typing import Optional

from sqlalchemy import Column, DateTime, Integer, String, Text, Float, Date
from sqlalchemy.orm import Mapped, mapped_column

from crosswordgen.db.session import Base


class Entry(Base):
    __tablename__ = "entries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    answer: Mapped[str] = mapped_column(String(64), index=True)
    length: Mapped[Optional[int]] = mapped_column(Integer, index=True, nullable=True)
    frequency: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    quality_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    pos: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    tags: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)
    language: Mapped[Optional[str]] = mapped_column(String(8), nullable=True)
    source: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)


class Clue(Base):
    __tablename__ = "clues"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    answer: Mapped[str] = mapped_column(String(64), index=True)
    clue: Mapped[str] = mapped_column(Text)
    source: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    difficulty: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    type: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    source_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    author: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    language: Mapped[Optional[str]] = mapped_column(String(8), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow
    )


class Puzzle(Base):
    __tablename__ = "puzzles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)
    # JSON representation of the puzzle (grid + clues)
    data: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow
    )
