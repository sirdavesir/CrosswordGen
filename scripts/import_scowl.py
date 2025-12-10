
"""Import entries from a SCOWL SQLite database into the crossword database.

This script expects:

- An existing SCOWL SQLite database containing a `scowl_v0` view.
- The crossword generator database to be initialized (run create_db.py first).

Usage examples:

    # Using default crossword.db (SQLite) and scowl.db in the current dir:
    python scripts/import_scowl.py --scowl-db scowl.db

    # With explicit DATABASE_URL:
    export DATABASE_URL="sqlite:///crossword.db"
    python scripts/import_scowl.py --scowl-db /path/to/scowl.db --min-length 3

The script is written for correctness and clarity first, not performance.
It may be slow on very large SCOWL databases; that can be optimized later.
"""

from __future__ import annotations

import argparse
import json
import sqlite3
import unicodedata
from typing import Optional

from sqlalchemy.orm import Session

from crosswordgen.db.session import get_session
from crosswordgen.data.models import Source, SourceEntry, LexicalEntry


# -------------------------------------------------------------------------
# Normalization logic (must match docs/requirements/normalization-spec.md)
# -------------------------------------------------------------------------


def normalize_answer(raw_word: str) -> str:
    """Normalize a raw word to a crossword-ready answer.

    Steps:
    - Uppercase
    - Unicode NFKD normalization
    - Strip combining marks (diacritics)
    - Remove any non A–Z characters
    """
    if raw_word is None:
        return ""

    # 1) Uppercase
    s = raw_word.upper()

    # 2) Unicode normalize and strip combining marks
    normalized = unicodedata.normalize("NFKD", s)
    stripped = "".join(ch for ch in normalized if not unicodedata.combining(ch))

    # 3) Keep only A–Z letters
    letters_only = "".join(ch for ch in stripped if "A" <= ch <= "Z")

    return letters_only


# -------------------------------------------------------------------------
# Import logic
# -------------------------------------------------------------------------


def get_or_create_scowl_source(session: Session, version: Optional[str]) -> Source:
    """Fetch or create the Source row representing SCOWL."""
    q = session.query(Source).filter(Source.name == "SCOWL")
    if version:
        q = q.filter(Source.version == version)
    source = q.first()
    if source is None:
        source = Source(
            name="SCOWL",
            version=version,
            description="SCOWL wordlist import",
        )
        session.add(source)
        session.flush()
    return source


def get_or_create_lexical_entry(
    session: Session, answer: str, length: int, language: str = "en"
) -> LexicalEntry:
    """Fetch or create a LexicalEntry by normalized answer."""
    entry = (
        session.query(LexicalEntry)
        .filter(LexicalEntry.answer == answer)
        .one_or_none()
    )
    if entry is None:
        entry = LexicalEntry(
            answer=answer,
            length=length,
            language=language,
        )
        session.add(entry)
        session.flush()
    return entry


def import_scowl(
    scowl_db_path: str,
    min_length: int = 3,
    scowl_version: Optional[str] = None,
    dry_run: bool = False,
) -> None:
    """Import SCOWL entries from scowl_db_path into the crossword DB."""

    # Connect to SCOWL SQLite database
    # conn = sqlite3.connect(scowl_db_path)
    conn = sqlite3.connect(f"file:{scowl_db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    cur.execute(
        """SELECT
                size,
                category,
                region,
                tag,
                pos,
                base_pos,
                pos_category,
                pos_class,
                usage_note,
                override,
                spelling,
                variant_level,
                legacy_level,
                word
            FROM scowl_v0
        """
    )

    rows = cur.fetchall()

    print(f"Loaded {len(rows)} rows from SCOWL scowl_v0.")

    with get_session() as session:
        source = get_or_create_scowl_source(session, scowl_version)

        created_entries = 0
        created_lexical = 0

        for row in rows:
            raw_word = row["word"]
            normalized = normalize_answer(raw_word)
            if not normalized:
                # No usable letters left after normalization
                length = None
            else:
                length = len(normalized)

            # Prepare optional metadata JSON for fields we don't model directly
            extra_meta = {
                "override": row["override"],
            }

            source_entry = SourceEntry(
                source_id=source.id,
                raw_word=raw_word,
                answer=normalized if normalized else None,
                length=length,
                size=row["size"],
                category=row["category"],
                region=row["region"],
                tag=row["tag"],
                usage_note=row["usage_note"],
                base_pos=row["base_pos"],
                pos=row["pos"],
                pos_category=row["pos_category"],
                pos_class=row["pos_class"],
                spelling=row["spelling"],
                variant_level=row["variant_level"],
                legacy_level=str(row["legacy_level"])
                if row["legacy_level"] is not None
                else None,
                raw_metadata_json=json.dumps(extra_meta),
            )

            lexical_entry = None
            if normalized and length is not None and length >= min_length:
                lexical_entry = get_or_create_lexical_entry(
                    session, normalized, length, language="en"
                )
                source_entry.lexical_entry_id = lexical_entry.id

            session.add(source_entry)
            created_entries += 1
            if lexical_entry is not None:
                created_lexical += 1

        if dry_run:
            session.rollback()
            print("Dry run: rolled back all changes.")
        else:
            # get_session context manager commits on successful exit
            print(
                f"Imported {created_entries} SourceEntry rows, "
                f"created/linked {created_lexical} LexicalEntry rows."
            )

    conn.close()


# -------------------------------------------------------------------------
# CLI
# -------------------------------------------------------------------------


def main() -> None:
    parser = argparse.ArgumentParser(description="Import SCOWL into crossword DB.")
    parser.add_argument(
        "--scowl-db",
        required=True,
        help="Path to SCOWL SQLite database (with scowl_v0 view)",
    )
    parser.add_argument(
        "--min-length",
        type=int,
        default=3,
        help="Minimum normalized answer length to promote to LexicalEntry (default: 3)",
    )
    parser.add_argument(
        "--scowl-version",
        type=str,
        default=None,
        help="Optional SCOWL version label to store in Source.version",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="If set, perform the import but roll back at the end.",
    )

    args = parser.parse_args()

    import_scowl(
        scowl_db_path=args.scowl_db,
        min_length=args.min_length,
        scowl_version=args.scowl_version,
        dry_run=args.dry_run,
    )


if __name__ == "__main__":
    main()
