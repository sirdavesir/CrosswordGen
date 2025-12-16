from __future__ import annotations

import argparse
import os
import sys
import unicodedata
from datetime import date
from typing import Dict, Optional

from sqlalchemy.orm import Session

from crosswordgen.db.session import get_session
from crosswordgen.data.models import Source, LexicalEntry, Clue


def normalize_answer(raw: str) -> str:
    """Normalize an answer for crossword use.

    - Uppercase
    - NFKD normalize
    - Strip combining marks
    - Keep only A–Z
    """
    if raw is None:
        return ""

    s = raw.strip().upper()
    if not s:
        return ""

    normalized = unicodedata.normalize("NFKD", s)
    stripped = "".join(ch for ch in normalized if not unicodedata.combining(ch))
    letters_only = "".join(ch for ch in stripped if "A" <= ch <= "Z")
    return letters_only


def get_or_create_source(session: Session, pubid: str) -> Source:
    """Get or create a minimal Source record for a given pubid."""
    src = session.query(Source).filter(Source.name == pubid).one_or_none()
    if src is None:
        src = Source(
            name=pubid,
            description=f"xd.saul.pw dataset, pubid={pubid}",
        )
        session.add(src)
        session.flush()
    return src


def get_or_create_lexical_entry(
    session: Session, answer: str, length: int, language: str = "en"
) -> LexicalEntry:
    """Get or create a LexicalEntry for a normalized answer."""
    entry = (
        session.query(LexicalEntry)
        .filter(LexicalEntry.answer == answer)
        .one_or_none()
    )
    if entry is None:
        entry = LexicalEntry(
            answer=answer,
            length=length,
            language=language,
        )
        session.add(entry)
        session.flush()
    return entry


def import_xd_tsv(tsv_path: str) -> None:
    """Import clues from an xd.saul.pw TSV file.

    Expected columns (with header row):

        pubid\tyear\tanswer\tclue

    Notes:
    - Rows with missing answer or clue are skipped.
    - Answers are normalized (letters only) before storing.
    - A minimal Source is created per pubid.
    - A LexicalEntry is created if one does not yet exist.
    - Clue.source_date is set to Jan 1 of the given year.
    """
    file_size = os.path.getsize(tsv_path)
    processed_lines = 0
    imported_clues = 0
    skipped_no_answer = 0
    skipped_no_clue = 0
    skipped_empty_normalized = 0

    # Cache Source objects by pubid to avoid repeated queries
    source_cache: Dict[str, Source] = {}

    with get_session() as session:
        with open(tsv_path, "r", encoding="utf-8", newline="") as f:
            # Read and check header line manually
            header_line = f.readline()
            if not header_line:
                print("Empty TSV file.")
                return

            header_parts = header_line.rstrip("\r\n").split("\t")
            expected_header = ["pubid", "year", "answer", "clue"]
            if [h.strip().lower() for h in header_parts] != expected_header:
                print(
                    "Warning: header does not match expected "
                    f"{expected_header}. Using columns by position.",
                    file=sys.stderr,
                )

            last_progress = -1
            skipped_malformed = 0
            skipped_errors = 0

            # Start counting from line 2 (line 1 is header)
            for lineno, line in enumerate(f, start=2):
                processed_lines += 1

                # Progress reporting based on file position
                try:
                    pos = f.tell()
                    progress = int(pos * 100 / file_size)
                except OSError:
                    progress = -1

                if progress != -1 and progress > last_progress:
                    last_progress = progress
                    print(
                        f"Progress: {progress}% ({processed_lines} lines)",
                        file=sys.stderr,
                    )

                # Skip completely empty lines
                if not line.strip():
                    continue

                try:
                    # Split into up to 4 parts:
                    # pubid, year, answer, clue (clue may contain tabs)
                    parts = line.rstrip("\r\n").split("\t", 3)

                    if len(parts) < 2:
                        skipped_malformed += 1
                        continue

                    pubid = parts[0].strip()
                    year_str = parts[1].strip()
                    raw_answer = parts[2].strip() if len(parts) > 2 else ""
                    clue_text = parts[3].strip() if len(parts) > 3 else ""

                    if not raw_answer:
                        skipped_no_answer += 1
                        continue
                    if not clue_text:
                        skipped_no_clue += 1
                        continue

                    normalized = normalize_answer(raw_answer)
                    if not normalized:
                        skipped_empty_normalized += 1
                        continue

                    if not pubid:
                        skipped_malformed += 1
                        continue

                    # Get or create source for pubid
                    src: Optional[Source] = source_cache.get(pubid)
                    if src is None:
                        src = get_or_create_source(session, pubid)
                        source_cache[pubid] = src

                    # Parse year -> date
                    try:
                        year = int(year_str)
                        clue_date = date(year, 1, 1)
                    except Exception:
                        clue_date = None

                    # Get/create lexical entry
                    lex = get_or_create_lexical_entry(
                        session,
                        answer=normalized,
                        length=len(normalized),
                        language="en",
                    )

                    clue = Clue(
                        answer=normalized,
                        lexical_entry_id=lex.id,
                        clue_text=clue_text,
                        language="en",
                        difficulty_label=None,
                        difficulty_score=None,
                        tags=None,
                        source_id=src.id,
                        source_date=clue_date,
                        author=None,
                    )
                    session.add(clue)
                    imported_clues += 1

                    # Flush periodically to keep memory usage bounded
                    if imported_clues % 10000 == 0:
                        session.flush()
                        print(
                            f"Imported {imported_clues} clues so far "
                            f"(processed {processed_lines} lines)...",
                            file=sys.stderr,
                        )

                except Exception as e:
                    # Catch *any* per-line error, report, and keep going
                    skipped_errors += 1
                    snippet = line[:200].rstrip("\r\n")
                    print(
                        f"Error on line {lineno}: {e!r}. "
                        f"Raw line (truncated to 200 chars): {snippet}",
                        file=sys.stderr,
                    )
                    continue

        print(f"Done. Processed {processed_lines} data lines.")
        print(f"Imported clues: {imported_clues}")
        print(f"Skipped (no answer): {skipped_no_answer}")
        print(f"Skipped (no clue): {skipped_no_clue}")
        print(f"Skipped (normalized empty): {skipped_empty_normalized}")
        print(f"Skipped (malformed row): {skipped_malformed}")
        print(f"Skipped (processing errors): {skipped_errors}")

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Import xd.saul.pw TSV clues into the crossword database."
    )
    parser.add_argument(
        "tsv_path",
        help="Path to the TSV file (pubid\\tyear\\tanswer\\tclue).",
    )
    args = parser.parse_args()

    import_xd_tsv(args.tsv_path)


if __name__ == "__main__":
    main()
