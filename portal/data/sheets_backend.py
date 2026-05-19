"""Google Sheets backend implementing VocabularyRepository."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime

import gspread
import pandas as pd
import streamlit as st

from portal.config import PROGRESS_COLUMNS, PROGRESS_WORKSHEET_NAME
from portal.data.repository import VocabularyRepository
from portal.models.vocabulary import (
    COL_STUDENT,
    COL_WORD,
    SORT_LESSON_DESC,
    STUDENT_VOCAB_COLUMNS,
    VOCAB_COLUMNS,
    normalize_vocab_dataframe,
    sort_vocab_df,
)


class SheetsRepository(VocabularyRepository):
    def format_error(self, exc: Exception) -> str:
        cause = getattr(exc, "__cause__", None)
        target = cause if cause is not None else exc
        message = str(target).strip()
        return message if message else repr(target)

    def _gsheets_config(self) -> dict:
        return st.secrets["connections"]["gsheets"]

    def _client(self) -> gspread.Client:
        cfg = self._gsheets_config()
        return gspread.service_account_from_dict(dict(cfg["service_account"]))

    def _spreadsheet(self):
        return self._client().open_by_url(self._gsheets_config()["spreadsheet"])

    def get_vocabulary_worksheet(self):
        return self._spreadsheet().get_worksheet(0)

    def get_progress_worksheet(self):
        spreadsheet = self._spreadsheet()
        try:
            return spreadsheet.worksheet(PROGRESS_WORKSHEET_NAME)
        except gspread.WorksheetNotFound:
            ws = spreadsheet.add_worksheet(
                title=PROGRESS_WORKSHEET_NAME,
                rows=1000,
                cols=len(PROGRESS_COLUMNS),
            )
            ws.append_row(PROGRESS_COLUMNS)
            return ws

    def _signature(self, rows: list) -> str:
        payload = json.dumps(
            {"row_count": len(rows), "last_row": rows[-1] if rows else []},
            ensure_ascii=False,
        )
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def pull_vocabulary_snapshot(self) -> tuple[pd.DataFrame, str]:
        worksheet = self.get_vocabulary_worksheet()
        values = worksheet.get_all_values()
        if not values:
            return pd.DataFrame(columns=VOCAB_COLUMNS), "empty"
        headers = values[0]
        rows = values[1:]
        df = normalize_vocab_dataframe(pd.DataFrame(rows, columns=headers))
        return df, self._signature(rows)

    def pull_progress_snapshot(self) -> tuple[pd.DataFrame, str]:
        worksheet = self.get_progress_worksheet()
        values = worksheet.get_all_values()
        if not values:
            return pd.DataFrame(columns=PROGRESS_COLUMNS), "empty"
        headers = values[0]
        rows = values[1:]
        df = pd.DataFrame(rows, columns=headers)
        for col in PROGRESS_COLUMNS:
            if col not in df.columns:
                df[col] = ""
        return df[PROGRESS_COLUMNS], self._signature(rows)

    def refresh_all(self, force: bool = False) -> bool:
        vocab_df, vocab_sig = self.pull_vocabulary_snapshot()
        progress_df, progress_sig = self.pull_progress_snapshot()
        prev_vocab = st.session_state.get("sheet_signature")
        prev_progress = st.session_state.get("progress_signature")
        changed = vocab_sig != prev_vocab or progress_sig != prev_progress
        if force or changed or st.session_state.get("sheet_df") is None:
            st.session_state["sheet_df"] = vocab_df
            st.session_state["progress_df"] = progress_df
            st.session_state["sheet_signature"] = vocab_sig
            st.session_state["progress_signature"] = progress_sig
            st.session_state["last_loaded_at"] = datetime.now().strftime("%H:%M:%S")
            return True
        return False

    def resolve_canonical_student_name(self, entered: str) -> str:
        df = st.session_state.get("sheet_df")
        if df is None or COL_STUDENT not in getattr(df, "columns", []):
            return entered.strip()
        target = entered.strip().casefold()
        if not target:
            return entered.strip()
        for raw in df[COL_STUDENT].dropna().astype(str).unique():
            s = str(raw).strip()
            if s.casefold() == target:
                return s
        return entered.strip()

    def word_exists_for_student(self, student: str, word: str) -> bool:
        df = st.session_state.get("sheet_df")
        if df is None or COL_STUDENT not in df.columns or COL_WORD not in df.columns:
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
        worksheet = self.get_vocabulary_worksheet()
        worksheet.append_row(
            [student, lesson, word, transliteration, translation, example, conjugations],
            value_input_option="USER_ENTERED",
        )

    def append_words_bulk(self, rows: list[list[str]]) -> int:
        if not rows:
            return 0
        worksheet = self.get_vocabulary_worksheet()
        worksheet.append_rows(rows, value_input_option="USER_ENTERED")
        return len(rows)

    def set_word_status(self, student: str, lesson: str, word: str, status: str) -> None:
        worksheet = self.get_progress_worksheet()
        values = worksheet.get_all_values()
        if not values:
            worksheet.append_row(PROGRESS_COLUMNS)
        headers = values[0] if values else PROGRESS_COLUMNS
        rows = values[1:] if len(values) > 1 else []
        lesson_s, word_s = str(lesson).strip(), str(word).strip()
        student_s = student.strip()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        updated = False
        new_rows: list[list[str]] = []
        for row in rows:
            padded = row + [""] * (len(PROGRESS_COLUMNS) - len(row))
            row_map = dict(zip(headers, padded))
            if (
                str(row_map.get("Student Name", "")).strip().casefold() == student_s.casefold()
                and str(row_map.get("Lesson", "")).strip() == lesson_s
                and str(row_map.get("Word", "")).strip() == word_s
            ):
                new_rows.append([student_s, lesson_s, word_s, status, now])
                updated = True
            else:
                new_rows.append(
                    [
                        str(row_map.get("Student Name", "")),
                        str(row_map.get("Lesson", "")),
                        str(row_map.get("Word", "")),
                        str(row_map.get("Status", "")),
                        str(row_map.get("Updated At", "")),
                    ]
                )
        if not updated:
            new_rows.append([student_s, lesson_s, word_s, status, now])
        worksheet.clear()
        worksheet.append_row(PROGRESS_COLUMNS)
        if new_rows:
            worksheet.append_rows(new_rows, value_input_option="USER_ENTERED")
        self.refresh_all(force=True)

    def get_student_vocabulary(self, student: str, sort_mode: str = SORT_LESSON_DESC) -> pd.DataFrame:
        sheet_df = st.session_state.get("sheet_df")
        if sheet_df is None or sheet_df.empty:
            return pd.DataFrame(columns=STUDENT_VOCAB_COLUMNS)
        sheet_df = normalize_vocab_dataframe(sheet_df)
        if COL_STUDENT not in sheet_df.columns:
            return pd.DataFrame()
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
