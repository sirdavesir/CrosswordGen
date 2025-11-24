from __future__ import annotations

from typing import List, Optional, Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Entry, Clue, Puzzle


class EntryRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add_entry(self, answer: str, frequency: int | None = None, tags: str | None = None) -> Entry:
        entry = Entry(answer=answer.upper(), frequency=frequency, tags=tags)
        self.session.add(entry)
        self.session.commit()
        self.session.refresh(entry)
        return entry

    def get_entry_by_answer(self, answer: str) -> Optional[Entry]:
        stmt = select(Entry).where(Entry.answer == answer.upper())
        return self.session.execute(stmt).scalar_one_or_none()

    def get_entries_by_prefix(self, prefix: str, limit: int = 100) -> List[Entry]:
        stmt = (
            select(Entry)
            .where(Entry.answer.like(prefix.upper() + "%"))
            .limit(limit)
        )
        return list(self.session.execute(stmt).scalars())


class ClueRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add_clue(
        self,
        answer: str,
        clue_text: str,
        source: str | None = None,
        difficulty: str | None = None,
    ) -> Clue:
        clue = Clue(
            answer=answer.upper(),
            clue=clue_text,
            source=source,
            difficulty=difficulty,
        )
        self.session.add(clue)
        self.session.commit()
        self.session.refresh(clue)
        return clue

    def get_clues_for_answer(self, answer: str, limit: int = 50) -> List[Clue]:
        stmt = (
            select(Clue)
            .where(Clue.answer == answer.upper())
            .limit(limit)
        )
        return list(self.session.execute(stmt).scalars())


class PuzzleRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def save_puzzle(self, title: str | None, data_json: str) -> Puzzle:
        puzzle = Puzzle(title=title, data=data_json)
        self.session.add(puzzle)
        self.session.commit()
        self.session.refresh(puzzle)
        return puzzle

    def get_recent_puzzles(self, limit: int = 20) -> List[Puzzle]:
        stmt = select(Puzzle).order_by(Puzzle.created_at.desc()).limit(limit)
        return list(self.session.execute(stmt).scalars())
