"""
Vocabulary data types and schema.

Sheet / storage columns (row 1 headers):
  Student Name | Lesson | Word | Transliteration | Translation/Definition |
  Usage Example | Verb Conjugations
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import pandas as pd

# --- Column names (Google Sheet headers) ---
COL_STUDENT = "Student Name"
COL_LESSON = "Lesson"
COL_WORD = "Word"
COL_TRANSLITERATION = "Transliteration"
COL_TRANSLATION = "Translation/Definition"
COL_USAGE = "Usage Example"
COL_CONJUGATIONS = "Verb Conjugations"

VOCAB_COLUMNS: list[str] = [
    COL_STUDENT,
    COL_LESSON,
    COL_WORD,
    COL_TRANSLITERATION,
    COL_TRANSLATION,
    COL_USAGE,
    COL_CONJUGATIONS,
]

# Columns returned for student-facing views (no Student Name)
STUDENT_VOCAB_COLUMNS: list[str] = [
    COL_LESSON,
    COL_WORD,
    COL_TRANSLITERATION,
    COL_TRANSLATION,
    COL_USAGE,
    COL_CONJUGATIONS,
]

SORT_LESSON_DESC = "lesson_desc"
SORT_ALPHABETICAL = "alphabetical"


@dataclass
class VocabEntry:
    """One vocabulary row for a student."""

    lesson: str
    word: str
    transliteration: str = ""
    translation: str = ""
    usage_example: str = ""
    verb_conjugations: str = ""
    student_name: str = ""

    @classmethod
    def from_series(cls, row: pd.Series, student: str = "") -> VocabEntry:
        return cls(
            lesson=str(row.get(COL_LESSON, "")).strip(),
            word=str(row.get(COL_WORD, "")).strip(),
            transliteration=str(row.get(COL_TRANSLITERATION, "")).strip(),
            translation=str(row.get(COL_TRANSLATION, "")).strip(),
            usage_example=str(row.get(COL_USAGE, "")).strip(),
            verb_conjugations=str(row.get(COL_CONJUGATIONS, "")).strip(),
            student_name=student,
        )

    def to_sheet_row(self) -> list[str]:
        return [
            self.student_name,
            self.lesson,
            self.word,
            self.transliteration,
            self.translation,
            self.usage_example,
            self.verb_conjugations,
        ]

    def is_verb(self) -> bool:
        return bool(self.verb_conjugations.strip())

    def has_transliteration(self) -> bool:
        return bool(self.transliteration.strip())


# Type alias for raw dict rows
VocabRow = dict[str, Any]


def normalize_vocab_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Ensure all vocab columns exist (backward-compatible with old sheets)."""
    out = df.copy()
    for col in VOCAB_COLUMNS:
        if col not in out.columns:
            out[col] = ""
    return out


def parse_conjugations(raw: str) -> dict[str, str]:
    """
    Parse verb conjugations cell.
    Accepts: "Present: הולך | Past: הלך | Future: ילך"
    or line-separated key: value pairs.
    """
    text = str(raw or "").strip()
    if not text:
        return {}
    result: dict[str, str] = {}
    chunks = text.replace("\n", "|").split("|")
    for chunk in chunks:
        part = chunk.strip()
        if not part:
            continue
        if ":" in part:
            key, _, val = part.partition(":")
            result[key.strip()] = val.strip()
        else:
            result[f"Form {len(result) + 1}"] = part
    return result


def sort_vocab_df(df: pd.DataFrame, mode: str) -> pd.DataFrame:
    """Sort vocabulary: lesson desc (default) or Hebrew word A→ת."""
    if df.empty:
        return df
    out = df.copy()
    if mode == SORT_ALPHABETICAL:
        out["_sort_key"] = out[COL_WORD].astype(str).str.strip()
        return out.sort_values("_sort_key", ascending=True, kind="stable").drop(
            columns=["_sort_key"], errors="ignore"
        )
    out["_lesson_num"] = pd.to_numeric(out[COL_LESSON], errors="coerce").fillna(0)
    return out.sort_values("_lesson_num", ascending=False, kind="stable").drop(
        columns=["_lesson_num"], errors="ignore"
    )
