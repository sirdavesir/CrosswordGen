"""Verify that the crossword database schema matches the ORM models.

This script uses SQLAlchemy's Inspector to introspect the existing database
and compares:

- Expected tables (from crosswordgen.data.models.Base.metadata)
- Expected columns (names) for each table

It reports:

- Missing tables
- Extra tables
- Missing columns
- Extra columns

Types are not strictly compared in v0; the focus is on structure and names.

Usage:

    export DATABASE_URL="sqlite:///crossword.db"
    python scripts/verify_schema.py
"""

from __future__ import annotations

from sqlalchemy import inspect

from crosswordgen.db.session import engine
from crosswordgen.data.models import Base


def verify_schema() -> int:
    inspector = inspect(engine)

    expected_tables = set(Base.metadata.tables.keys())
    actual_tables = set(inspector.get_table_names())

    exit_code = 0

    missing_tables = expected_tables - actual_tables
    extra_tables = actual_tables - expected_tables

    if missing_tables:
        print("Missing tables:")
        for t in sorted(missing_tables):
            print(f"  - {t}")
        exit_code = 1
    if extra_tables:
        print("Extra tables (present in DB but not in models):")
        for t in sorted(extra_tables):
            print(f"  - {t}")

    # Compare columns for tables that exist in both
    for table_name in sorted(expected_tables & actual_tables):
        expected_cols = {
            col.name for col in Base.metadata.tables[table_name].columns
        }
        actual_cols = {col["name"] for col in inspector.get_columns(table_name)}

        missing_cols = expected_cols - actual_cols
        extra_cols = actual_cols - expected_cols

        if missing_cols or extra_cols:
            print(f"\nTable '{table_name}' differs:")
        if missing_cols:
            print("  Missing columns:")
            for c in sorted(missing_cols):
                print(f"    - {c}")
            exit_code = 1
        if extra_cols:
            print("  Extra columns:")
            for c in sorted(extra_cols):
                print(f"    - {c}")

    if exit_code == 0:
        print("Schema matches ORM models (tables and column names).")

    return exit_code


def main() -> None:
    code = verify_schema()
    raise SystemExit(code)


if __name__ == "__main__":
    main()
