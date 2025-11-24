from __future__ import annotations

import os
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session, declarative_base

# Default to SQLite for dev, allow override to MySQL via DATABASE_URL
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./crossword.db")

engine = create_engine(
    DATABASE_URL,
    future=True,
    echo=False,
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    future=True,
)

Base = declarative_base()


def get_session() -> Generator[Session, None, None]:
    """Dependency-style session provider (useful for FastAPI).

    Example usage:

    ```python
    with SessionLocal() as session:
        ...
    ```
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
