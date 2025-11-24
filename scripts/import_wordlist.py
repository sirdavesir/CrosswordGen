from __future__ import annotations

import argparse
import csv
import os
from typing import Optional

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from crosswordgen.db.session import Base
from crosswordgen.data.models import Entry


def parse_int(value: str | None) -> Optional[int]:
    if value is None:
        return None
    value = value.strip()
    if not value:
        return None
    try:
        return int(value)
    except ValueError:
        return None


def parse_float(value: str | None) -> Optional[float]:
    if value is None:
        return None
    value = value.strip()
    if not value:
        return None
    try:
        return float(value)
    except ValueError:
        return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Import a wordlist CSV into the database.")
    parser.add_argument("csv_path", help="Path to the wordlist CSV file.")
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
            if not answer_raw:
                continue
            answer = answer_raw.upper()

            length = parse_int(row.get("length"))
            freq = parse_int(row.get("freq"))
            quality_score = parse_float(row.get("quality_score"))
            pos = (row.get("pos") or "").strip() or None
            tags = (row.get("tags") or "").strip() or None
            language = (row.get("language") or "").strip() or "en"
            source = (row.get("source") or "").strip() or None
            notes = (row.get("notes") or "").strip() or None

            entry = Entry(
                answer=answer,
                length=length,
                frequency=freq,
                quality_score=quality_score,
                pos=pos,
                tags=tags,
                language=language,
                source=source,
                notes=notes,
            )
            session.add(entry)
            count += 1

            if count % 1000 == 0:
                session.commit()
                print(f"Imported {count} entries...")

        session.commit()
        print(f"Import complete. Total entries imported: {count}")


if __name__ == "__main__":
    main()
