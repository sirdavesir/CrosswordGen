from __future__ import annotations

import re
from typing import Iterable


def clue_contains_answer(answer: str, clue: str) -> bool:
    """Return True if the clue text appears to contain the answer.

    This is a simple heuristic we can refine later.
    """
    pattern = re.escape(answer)
    return re.search(pattern, clue, flags=re.IGNORECASE) is not None


def has_duplicate_clues(clues: Iterable[str]) -> bool:
    """Return True if there are duplicate or nearly duplicate clues.

    For now, this just checks exact duplicates.
    """
    seen: set[str] = set()
    for c in clues:
        normalized = c.strip().lower()
        if normalized in seen:
            return True
        seen.add(normalized)
    return False
