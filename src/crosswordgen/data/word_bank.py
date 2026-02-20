from __future__ import annotations

import os
import sqlite3
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Sequence


def _resolve_sqlite_path(database_url: str) -> str:
    if database_url.startswith("sqlite:///"):
        return database_url[len("sqlite:///") :]
    if database_url.startswith("sqlite://"):
        return database_url[len("sqlite://") :]
    raise ValueError("Only sqlite database URLs are supported for word lookup.")


def _normalize_word(raw: str) -> Optional[str]:
    word = raw.strip()
    if not word:
        return None
    if not word.isalpha():
        return None
    return word.upper()


@dataclass
class WordBank:
    words_by_length: Dict[int, List[str]]

    def match(self, pattern: str) -> List[str]:
        """Return words matching a pattern of letters and '.' wildcards."""
        pattern = pattern.upper()
        candidates = self.words_by_length.get(len(pattern), [])
        if not candidates:
            return []
        return [word for word in candidates if _matches_pattern(word, pattern)]


def _matches_pattern(word: str, pattern: str) -> bool:
    for ch_word, ch_pattern in zip(word, pattern):
        if ch_pattern in (".", "?"):
            continue
        if ch_word != ch_pattern:
            return False
    return True


def build_word_bank(words: Iterable[str]) -> WordBank:
    words_by_length: Dict[int, List[str]] = {}
    seen: set[str] = set()
    for raw in words:
        normalized = _normalize_word(raw)
        if not normalized or normalized in seen:
            continue
        seen.add(normalized)
        words_by_length.setdefault(len(normalized), []).append(normalized)
    return WordBank(words_by_length=words_by_length)


def load_words_from_file(path: str) -> WordBank:
    with open(path, "r", encoding="utf-8") as handle:
        return build_word_bank(line.split()[0] for line in handle if line.strip())


def load_words_from_sqlite(
    database_url: Optional[str],
    lengths: Sequence[int],
) -> WordBank:
    db_url = database_url or os.getenv("DATABASE_URL", "sqlite:///crossword.db")
    db_path = _resolve_sqlite_path(db_url)
    if not os.path.exists(db_path):
        raise FileNotFoundError(f"SQLite database not found: {db_path}")
    if not lengths:
        raise ValueError("No word lengths provided for lookup.")

    placeholders = ",".join("?" for _ in lengths)
    query = f"SELECT answer FROM lexical_entries WHERE length IN ({placeholders})"

    words: List[str] = []
    with sqlite3.connect(db_path) as conn:
        try:
            cursor = conn.execute(query, list(lengths))
        except sqlite3.OperationalError:
            query = f"SELECT answer FROM source_entries WHERE length IN ({placeholders})"
            cursor = conn.execute(query, list(lengths))
        for (answer,) in cursor.fetchall():
            if answer:
                words.append(str(answer))

    return build_word_bank(words)
