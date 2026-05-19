"""
Data layer facade — UI code imports from here only.

Backend selected via secrets `[backend].type`: `sheets` (default) | `local`
"""

from __future__ import annotations

import streamlit as st

from portal.data.repository import VocabularyRepository

_repo: VocabularyRepository | None = None


def get_repository() -> VocabularyRepository:
    global _repo
    if _repo is not None:
        return _repo
    backend_type = "sheets"
    try:
        backend_type = st.secrets.get("backend", {}).get("type", "sheets")
    except Exception:
        pass
    if backend_type == "local":
        from portal.data.local_backend import LocalJsonRepository

        _repo = LocalJsonRepository()
    else:
        from portal.data.sheets_backend import SheetsRepository

        _repo = SheetsRepository()
    return _repo


def refresh_all_data(force: bool = False) -> bool:
    return get_repository().refresh_all(force)


def resolve_canonical_student_name(entered: str) -> str:
    return get_repository().resolve_canonical_student_name(entered)


def word_exists_for_student(student: str, word: str) -> bool:
    return get_repository().word_exists_for_student(student, word)


def append_word_row(
    student: str,
    lesson: str,
    word: str,
    translation: str,
    example: str,
    transliteration: str = "",
    conjugations: str = "",
) -> None:
    get_repository().append_word_row(
        student, lesson, word, translation, example, transliteration, conjugations
    )


def append_words_bulk(rows: list[list[str]]) -> int:
    return get_repository().append_words_bulk(rows)


def set_word_status(student: str, lesson: str, word: str, status: str) -> None:
    get_repository().set_word_status(student, lesson, word, status)


def get_student_vocabulary(student: str, sort_mode: str | None = None) -> "pd.DataFrame":
    import pandas as pd
    from portal.models.vocabulary import SORT_LESSON_DESC

    mode = sort_mode or st.session_state.get("vocab_sort_mode", SORT_LESSON_DESC)
    return get_repository().get_student_vocabulary(student, mode)


def get_student_progress_map(student: str) -> dict[tuple[str, str], str]:
    return get_repository().get_student_progress_map(student)


def format_error(exc: Exception) -> str:
    return get_repository().format_error(exc)
