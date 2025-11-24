
# CLI Commands

This document describes the command-line tools available in the Crossword Generator project.

## Basic Usage

```bash
python -m crosswordgen.cli.main --help
```

Example:

```bash
python -m crosswordgen.cli.main generate --size 15x15 --output puzzle.json
```

This generates a puzzle (currently an empty grid placeholder) and saves it to `puzzle.json`.

---

## Data Import Commands

The project includes standalone scripts for importing **wordlists** and **clues** into your configured database (SQLite by default, MySQL supported).

These scripts are located in the `scripts/` directory.

### Import Wordlists

```bash
python scripts/import_wordlist.py path/to/wordlist.csv
```

### Import Clues

```bash
python scripts/import_clues.py path/to/clues.csv
```

### Using MySQL Instead of SQLite

Specify a database via environment variable:

```bash
export DATABASE_URL="mysql+pymysql://user:pass@localhost:3306/crossword"

python scripts/import_wordlist.py path/to/wordlist.csv
python scripts/import_clues.py path/to/clues.csv
```

Or by passing the database URL as an argument:

```bash
python scripts/import_wordlist.py path/to/wordlist.csv --database-url "mysql+pymysql://user:pass@localhost:3306/crossword"
python scripts/import_clues.py path/to/clues.csv --database-url "mysql+pymysql://user:pass@localhost:3306/crossword"
```

### Notes

- All `answer` fields are normalized to uppercase.
- Missing metadata fields are safely defaulted.
- Tables are created automatically if they do not exist.

---

More CLI commands will be added as the engine grows.
