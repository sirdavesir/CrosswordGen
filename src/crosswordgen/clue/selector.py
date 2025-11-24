from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Sequence

from crosswordgen.data.repositories import ClueRepository
from crosswordgen.data.models import Clue


@dataclass
class ClueSelectionConfig:
    difficulty: Optional[str] = None  # e.g. "easy", "medium", "hard"


class ClueSelector:
    """Simple clue selection helper.

    This is a placeholder implementation. For now, it just fetches clues for
    the given answer and returns the first one that roughly matches the
    requested difficulty (if any).
    """

    def __init__(self, repo: ClueRepository) -> None:
        self.repo = repo

    def select_clue(self, answer: str, config: ClueSelectionConfig | None = None) -> Optional[Clue]:
        clues: Sequence[Clue] = self.repo.get_clues_for_answer(answer)
        if not clues:
            return None

        if config and config.difficulty:
            for clue in clues:
                if clue.difficulty == config.difficulty:
                    return clue

        # Fallback: first available clue
        return clues[0]
