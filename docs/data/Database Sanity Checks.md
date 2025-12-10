# Crossword Generator Database Sanity Checks
## 1. The Basics
From your project directory:

    $ sqlite3 crossword.db

### Then, at the sqlite prompt:

See all tables

    .tables

See the full schema for the core tables

    .schema sources
    .schema source_entries
    .schema lexical_entries
    .schema clues
    .schema puzzles
    .schema puzzle_entries
    .schema puzzle_clues

See column details (names & types) for critical tables

    PRAGMA table_info('source_entries');
    PRAGMA table_info('lexical_entries');
    PRAGMA table_info('clues');
    PRAGMA table_info('puzzle_entries');

### Quick sanity checks

Count of lexical entries:

    SELECT COUNT(*) FROM lexical_entries;

Sample SourceEntry rows:

    SELECT raw_word, answer, length
    FROM source_entries
    LIMIT 10;

Sample LexicalEntry rows:

    SELECT answer, length
    FROM lexical_entries
    ORDER BY length, answer
    LIMIT 20;

Check that every LexicalEntry has at least one SourceEntry:

    SELECT COUNT(DISTINCT lexical_entry_id)
    FROM source_entries
    WHERE lexical_entry_id IS NOT NULL;

You can also look at any mismatch between lengths:

    SELECT se.answer, se.length, le.length
    FROM source_entries se
    JOIN lexical_entries le ON se.lexical_entry_id = le.id
    WHERE se.answer IS NOT NULL
    AND se.length IS NOT NULL
    AND se.length != le.length
    LIMIT 20;

If that last query returns 0 rows, your normalization + linking is internally consistent.
