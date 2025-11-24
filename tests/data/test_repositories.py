from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from crosswordgen.db.session import Base
from crosswordgen.data.repositories import EntryRepository, ClueRepository


def get_in_memory_session():
    engine = create_engine("sqlite:///:memory:", future=True)
    TestingSessionLocal = sessionmaker(
        autocommit=False, autoflush=False, bind=engine, future=True
    )
    Base.metadata.create_all(bind=engine)
    return TestingSessionLocal()


def test_entry_repository_add_and_get():
    session = get_in_memory_session()
    repo = EntryRepository(session)

    entry = repo.add_entry("test")
    fetched = repo.get_entry_by_answer("test")
    assert fetched is not None
    assert fetched.id == entry.id


def test_clue_repository_add_and_get():
    session = get_in_memory_session()
    repo = ClueRepository(session)

    clue = repo.add_clue("test", "This is a test clue.")
    clues = repo.get_clues_for_answer("test")
    assert len(clues) == 1
    assert clues[0].id == clue.id
