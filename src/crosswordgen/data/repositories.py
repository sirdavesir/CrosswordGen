from __future__ import annotations

from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from crosswordgen.data.models import Clue, LexicalEntry


class EntryRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add_entry(self, answer: str, frequency: float | None = None, tags: str | None = None) -> LexicalEntry:
        normalized = answer.strip().upper()
        entry = LexicalEntry(
            answer=normalized,
            length=len(normalized),
            frequency_score=frequency,
            tags=tags,
        )
        self.session.add(entry)
        self.session.commit()
        self.session.refresh(entry)
        return entry

    def get_entry_by_answer(self, answer: str) -> Optional[LexicalEntry]:
        normalized = answer.strip().upper()
        stmt = select(LexicalEntry).where(LexicalEntry.answer == normalized)
        return self.session.execute(stmt).scalar_one_or_none()

    def get_entries_by_prefix(self, prefix: str, limit: int = 100) -> List[LexicalEntry]:
        normalized = prefix.strip().upper()
        stmt = (
            select(LexicalEntry)
            .where(LexicalEntry.answer.like(normalized + "%"))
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
            answer=answer.strip().upper(),
            clue_text=clue_text,
            difficulty_label=difficulty,
        )
        self.session.add(clue)
        self.session.commit()
        self.session.refresh(clue)
        return clue

    def get_clues_for_answer(self, answer: str, limit: int = 50) -> List[Clue]:
        normalized = answer.strip().upper()
        stmt = (
            select(Clue)
            .where(Clue.answer == normalized)
            .limit(limit)
        )
        return list(self.session.execute(stmt).scalars())
