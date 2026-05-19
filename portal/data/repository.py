"""
Data access abstraction — swap backends without changing UI code.

Configure in `.streamlit/secrets.toml`:

  [backend]
  type = "sheets"   # default — Google Sheets
  # type = "local"  # JSON files in `data/store/` (offline / dev)
"""

from __future__ import annotations

from abc import ABC, abstractmethod

import pandas as pd


class VocabularyRepository(ABC):
    @abstractmethod
    def refresh_all(self, force: bool = False) -> bool: ...

    @abstractmethod
    def resolve_canonical_student_name(self, entered: str) -> str: ...

    @abstractmethod
    def word_exists_for_student(self, student: str, word: str) -> bool: ...

    @abstractmethod
    def append_word_row(
        self,
        student: str,
        lesson: str,
        word: str,
        translation: str,
        example: str,
        transliteration: str = "",
        conjugations: str = "",
    ) -> None: ...

    @abstractmethod
    def append_words_bulk(self, rows: list[list[str]]) -> int: ...

    @abstractmethod
    def set_word_status(self, student: str, lesson: str, word: str, status: str) -> None: ...

    @abstractmethod
    def get_student_vocabulary(self, student: str, sort_mode: str) -> pd.DataFrame: ...

    @abstractmethod
    def get_student_progress_map(self, student: str) -> dict[tuple[str, str], str]: ...

    @abstractmethod
    def format_error(self, exc: Exception) -> str: ...
