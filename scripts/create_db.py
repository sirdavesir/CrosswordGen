"""
create_db.py

Create (or recreate) the CrosswordGen database schema.

This version supports puzzles.circled_cells (TEXT, nullable).

Usage:
  python scripts/create_db.py --db ./crossword.db --force
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from crosswordgen.data.models import Base
from crosswordgen.db.session import get_engine


def create_db(db_path: str, force: bool = False) -> None:
    p = Path(db_path)

    if p.exists() and force:
        p.unlink()

    engine = get_engine(db_path)
    Base.metadata.create_all(engine)
    print(f"Database schema created at: {p.resolve()}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Create the crosswordgen database schema.")
    parser.add_argument("--db", dest="db_path", help="Path to the SQLite db file. Defaults to DATABASE_URL environment variable.")
    parser.add_argument("--force", action="store_true", help="Delete and recreate the DB if it exists.")
    args = parser.parse_args(argv)

    db_path = args.db_path or os.environ.get("DATABASE_URL")
    if not db_path:
        parser.error("Database path not provided and DATABASE_URL is not set.")

    create_db(db_path, force=args.force)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
