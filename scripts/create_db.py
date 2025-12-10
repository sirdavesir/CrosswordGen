
"""Initialize the crossword generator database.

Usage:
    export DATABASE_URL="sqlite:///crossword.db"  # or MySQL URL
    python scripts/create_db.py
"""

from crosswordgen.db.session import engine
from crosswordgen.data.models import Base


def main() -> None:
    Base.metadata.create_all(bind=engine)
    print("Database schema created/updated successfully.")


if __name__ == "__main__":
    main()
