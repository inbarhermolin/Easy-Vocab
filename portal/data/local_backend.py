"""
Local JSON file backend — no Google API required.

Files: data/store/vocabulary.json, data/store/progress.json
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

from portal.config import PROGRESS_COLUMNS
from portal.data.repository import VocabularyRepository
from portal.models.vocabulary import (
    COL_CONJUGATIONS,
    COL_LESSON,
    COL_STUDENT,
    COL_TRANSLATION,
    COL_TRANSLITERATION,
    COL_USAGE,
    COL_WORD,
    SORT_LESSON_DESC,
    STUDENT_VOCAB_COLUMNS,
    VOCAB_COLUMNS,
    normalize_vocab_dataframe,
    sort_vocab_df,
)

_STORE = Path(__file__).resolve().parents[2] / "data" / "store"
_VOCAB_FILE = _STORE / "vocabulary.json"
_PROGRESS_FILE = _STORE / "progress.json"


def _ensure_store() -> None:
    _STORE.mkdir(parents=True, exist_ok=True)
    if not _VOCAB_FILE.exists():
        _VOCAB_FILE.write_text("[]", encoding="utf-8")
    if not _PROGRESS_FILE.exists():
        _PROGRESS_FILE.write_text("[]", encoding="utf-8")


def _load_json(path: Path) -> list[dict]:
    _ensure_store()
    raw = path.read_text(encoding="utf-8").strip()
    return json.loads(raw) if raw else []


def _save_json(path: Path, rows: list[dict]) -> None:
    _ensure_store()
    path.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")


class LocalJsonRepository(VocabularyRepository):
    def format_error(self, exc: Exception) -> str:
        return str(exc).strip() or repr(exc)

    def refresh_all(self, force: bool = False) -> bool:
        vocab_rows = _load_json(_VOCAB_FILE)
        progress_rows = _load_json(_PROGRESS_FILE)
        vocab_df = normalize_vocab_dataframe(pd.DataFrame(vocab_rows))
        progress_df = pd.DataFrame(progress_rows)
        for col in PROGRESS_COLUMNS:
            if col not in progress_df.columns:
                progress_df[col] = ""

        sig = hash(json.dumps(vocab_rows, ensure_ascii=False, default=str))
        prev = st.session_state.get("sheet_signature")
        changed = sig != prev

        if force or changed or st.session_state.get("sheet_df") is None:
            st.session_state["sheet_df"] = vocab_df
            st.session_state["progress_df"] = progress_df
            st.session_state["sheet_signature"] = sig
            st.session_state["progress_signature"] = sig
            st.session_state["last_loaded_at"] = datetime.now().strftime("%H:%M:%S")
            return True
        return False

    def resolve_canonical_student_name(self, entered: str) -> str:
        df = st.session_state.get("sheet_df")
        if df is None or COL_STUDENT not in getattr(df, "columns", []):
            return entered.strip()
        target = entered.strip().casefold()
        for raw in df[COL_STUDENT].dropna().astype(str).unique():
            s = str(raw).strip()
            if s.casefold() == target:
                return s
        return entered.strip()

    def word_exists_for_student(self, student: str, word: str) -> bool:
        df = st.session_state.get("sheet_df")
        if df is None or df.empty:
            return False
        mask = (
            df[COL_STUDENT].astype(str).str.strip().str.casefold() == student.strip().casefold()
        ) & (df[COL_WORD].astype(str).str.strip().str.casefold() == word.strip().casefold())
        return bool(mask.any())

    def append_word_row(
        self,
        student: str,
        lesson: str,
        word: str,
        translation: str,
        example: str,
        transliteration: str = "",
        conjugations: str = "",
    ) -> None:
        rows = _load_json(_VOCAB_FILE)
        rows.append(
            {
                COL_STUDENT: student,
                COL_LESSON: lesson,
                COL_WORD: word,
                COL_TRANSLITERATION: transliteration,
                COL_TRANSLATION: translation,
                COL_USAGE: example,
                COL_CONJUGATIONS: conjugations,
            }
        )
        _save_json(_VOCAB_FILE, rows)
        self.refresh_all(force=True)

    def append_words_bulk(self, rows: list[list[str]]) -> int:
        existing = _load_json(_VOCAB_FILE)
        for row in rows:
            padded = row + [""] * (len(VOCAB_COLUMNS) - len(row))
            existing.append(dict(zip(VOCAB_COLUMNS, padded[: len(VOCAB_COLUMNS)])))
        _save_json(_VOCAB_FILE, existing)
        self.refresh_all(force=True)
        return len(rows)

    def set_word_status(self, student: str, lesson: str, word: str, status: str) -> None:
        rows = _load_json(_PROGRESS_FILE)
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        updated = False
        for r in rows:
            if (
                str(r.get("Student Name", "")).strip().casefold() == student.strip().casefold()
                and str(r.get("Lesson", "")).strip() == str(lesson).strip()
                and str(r.get("Word", "")).strip() == str(word).strip()
            ):
                r["Status"] = status
                r["Updated At"] = now
                updated = True
                break
        if not updated:
            rows.append(
                {
                    "Student Name": student.strip(),
                    "Lesson": str(lesson).strip(),
                    "Word": str(word).strip(),
                    "Status": status,
                    "Updated At": now,
                }
            )
        _save_json(_PROGRESS_FILE, rows)
        self.refresh_all(force=True)

    def get_student_vocabulary(self, student: str, sort_mode: str = SORT_LESSON_DESC) -> pd.DataFrame:
        sheet_df = st.session_state.get("sheet_df")
        if sheet_df is None or sheet_df.empty:
            return pd.DataFrame(columns=STUDENT_VOCAB_COLUMNS)
        sheet_df = normalize_vocab_dataframe(sheet_df)
        user_df = sheet_df[
            sheet_df[COL_STUDENT].astype(str).str.strip().str.casefold()
            == student.strip().casefold()
        ][STUDENT_VOCAB_COLUMNS].copy()
        return sort_vocab_df(user_df, sort_mode)

    def get_student_progress_map(self, student: str) -> dict[tuple[str, str], str]:
        progress_df = st.session_state.get("progress_df")
        if progress_df is None or progress_df.empty:
            return {}
        result: dict[tuple[str, str], str] = {}
        target = student.strip().casefold()
        for _, row in progress_df.iterrows():
            if str(row.get("Student Name", "")).strip().casefold() != target:
                continue
            lesson = str(row.get("Lesson", "")).strip()
            w = str(row.get("Word", "")).strip()
            status = str(row.get("Status", "")).strip().lower()
            if lesson and w and status:
                result[(lesson, w)] = status
        return result
