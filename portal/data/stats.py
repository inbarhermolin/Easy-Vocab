"""Dashboard statistics derived from vocabulary + progress data."""

from __future__ import annotations

from datetime import date, timedelta

import pandas as pd

from portal.config import STATUS_HALF, STATUS_KNOWN, STATUS_REVIEW, STATUS_UNSET
from portal.data import get_student_progress_map


def _parse_activity_dates(progress_df: pd.DataFrame | None, student: str) -> list[date]:
    if progress_df is None or progress_df.empty:
        return []
    target = student.strip().casefold()
    dates: list[date] = []
    for _, row in progress_df.iterrows():
        if str(row.get("Student Name", "")).strip().casefold() != target:
            continue
        raw = str(row.get("Updated At", "")).strip()
        if not raw:
            continue
        try:
            dates.append(pd.to_datetime(raw).date())
        except (ValueError, TypeError):
            continue
    return sorted(set(dates))


def compute_learning_streak(activity_dates: list[date], today: date | None = None) -> int:
    if not activity_dates:
        return 0
    today = today or date.today()
    date_set = set(activity_dates)
    streak = 0
    cursor = today
    if cursor not in date_set:
        cursor = today - timedelta(days=1)
    while cursor in date_set:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def compute_dashboard_stats(student: str, vocab_df: pd.DataFrame) -> dict:
    progress_map = get_student_progress_map(student)
    progress_df = None
    try:
        import streamlit as st

        progress_df = st.session_state.get("progress_df")
    except Exception:
        pass

    total_words = len(vocab_df)
    from portal.models.vocabulary import COL_LESSON

    lessons = vocab_df[COL_LESSON].dropna().astype(str).str.strip()
    lessons = lessons[lessons != ""]
    total_lessons = lessons.nunique() if not vocab_df.empty else 0

    counts = {
        STATUS_KNOWN: 0,
        STATUS_HALF: 0,
        STATUS_REVIEW: 0,
        STATUS_UNSET: 0,
    }
    from portal.models.vocabulary import COL_LESSON, COL_WORD

    for _, row in vocab_df.iterrows():
        key = (str(row[COL_LESSON]).strip(), str(row[COL_WORD]).strip())
        status = progress_map.get(key, STATUS_UNSET)
        if status not in counts:
            status = STATUS_UNSET
        counts[status] += 1

    activity_dates = _parse_activity_dates(progress_df, student)
    streak = compute_learning_streak(activity_dates)

    return {
        "total_lessons": total_lessons,
        "total_words": total_words,
        "learning_streak": streak,
        "status_counts": counts,
        "activity_dates": activity_dates,
    }
