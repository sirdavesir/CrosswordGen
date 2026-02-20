from __future__ import annotations

import os
import sqlite3
from dataclasses import dataclass
from typing import Optional

from .word_bank import _resolve_sqlite_path


@dataclass
class ClueSource:
    db_path: str

    @classmethod
    def from_database_url(cls, database_url: Optional[str]) -> "ClueSource":
        db_url = database_url or os.getenv("DATABASE_URL", "sqlite:///crossword.db")
        db_path = _resolve_sqlite_path(db_url)
        if not os.path.exists(db_path):
            raise FileNotFoundError(f"SQLite database not found: {db_path}")
        return cls(db_path=db_path)

    def get_clue(self, answer: str, difficulty: Optional[str] = None) -> Optional[str]:
        """Fetch a clue for an answer, optionally matching difficulty."""
        query = "SELECT clue_text, difficulty_label FROM clues WHERE answer = ?"
        with sqlite3.connect(self.db_path) as conn:
            try:
                rows = conn.execute(query, (answer.upper(),)).fetchall()
            except sqlite3.OperationalError:
                return None
        if not rows:
            return None
        if difficulty:
            for clue_text, difficulty_label in rows:
                if difficulty_label == difficulty:
                    return clue_text
        return rows[0][0]
