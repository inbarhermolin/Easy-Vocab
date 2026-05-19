"""Shared deck helpers for mini-games."""

from __future__ import annotations

import random

import pandas as pd
import streamlit as st

from portal.data import get_student_vocabulary
from portal.models.vocabulary import COL_TRANSLATION, COL_WORD


def load_game_deck(student: str, min_words: int = 4) -> pd.DataFrame | None:
    df = get_student_vocabulary(student)
    if df.empty:
        return None
    df = df.copy()
    df[COL_WORD] = df[COL_WORD].astype(str).str.strip()
    df[COL_TRANSLATION] = df[COL_TRANSLATION].astype(str).str.strip()
    df = df[(df[COL_WORD] != "") & (df[COL_TRANSLATION] != "")]
    if len(df) < min_words:
        return None
    return df


def shuffle_deck(df: pd.DataFrame) -> list[int]:
    indices = list(range(len(df)))
    rng = random.Random(st.session_state.get("games_seed", 42))
    rng.shuffle(indices)
    return indices
