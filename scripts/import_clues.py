from __future__ import annotations

import argparse
import csv
import os
from datetime import datetime
from typing import Optional

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from crosswordgen.db.session import Base
from crosswordgen.data.models import Clue


def parse_date(value: str | None) -> Optional[datetime.date]:
    if value is None:
        return None
    value = value.strip()
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Import a clues CSV into the database.")
    parser.add_argument("csv_path", help="Path to the clues CSV file.")
    parser.add_argument(
        "--database-url",
        dest="database_url",
        default=os.getenv("DATABASE_URL", "sqlite:///./crossword.db"),
        help="SQLAlchemy database URL (default: env DATABASE_URL or sqlite:///./crossword.db).",
    )
    args = parser.parse_args()

    engine = create_engine(args.database_url, future=True)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)

    # Create tables if they do not exist
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as session, open(args.csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        count = 0
        for row in reader:
            answer_raw = (row.get("answer") or "").strip()
            clue_text = (row.get("clue") or "").strip()

            if not answer_raw or not clue_text:
                continue

            answer = answer_raw.upper()
            difficulty = (row.get("difficulty") or "").strip() or None
            ctype = (row.get("type") or "").strip() or None
            source = (row.get("source") or "").strip() or None
            source_date = parse_date(row.get("source_date"))
            author = (row.get("author") or "").strip() or None
            language = (row.get("language") or "").strip() or "en"
            notes = (row.get("notes") or "").strip() or None

            clue = Clue(
                answer=answer,
                clue=clue_text,
                difficulty=difficulty,
                type=ctype,
                source=source,
                source_date=source_date,
                author=author,
                language=language,
                notes=notes,
            )
            session.add(clue)
            count += 1

            if count % 1000 == 0:
                session.commit()
                print(f"Imported {count} clues...")

        session.commit()
        print(f"Import complete. Total clues imported: {count}")


if __name__ == "__main__":
    main()
