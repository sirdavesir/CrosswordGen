
from __future__ import annotations

import os
from contextlib import contextmanager
from typing import Iterator

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker, Session

from crosswordgen.data.models import Base


DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///crossword.db")

# echo=False keeps SQLAlchemy quiet by default; can toggle via env if needed.
engine = create_engine(DATABASE_URL, future=True)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
    future=True,
)


def get_engine(db_url: Optional[str] = None) -> Engine:
    """
    Return a SQLAlchemy Engine.

    - If db_url is provided, use it.
    - Otherwise, use DATABASE_URL (same value the module-level `engine` uses).
    """
    url = db_url or DATABASE_URL
    return create_engine(url, future=True)


@contextmanager
def get_session() -> Iterator[Session]:
    """Provide a transactional scope around a series of operations."""
    session: Session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
