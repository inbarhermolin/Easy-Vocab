"""Shared vocabulary display helpers — bilingual, new fields."""

from __future__ import annotations

import hashlib
import html
import json

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from portal.config import (
    STATUS_HALF,
    STATUS_KNOWN,
    STATUS_LABELS_EN,
    STATUS_LABELS_HE,
    STATUS_REVIEW,
    STATUS_UNSET,
)
from portal.data import set_word_status
from portal.models.vocabulary import (
    COL_CONJUGATIONS,
    COL_LESSON,
    COL_TRANSLATION,
    COL_TRANSLITERATION,
    COL_USAGE,
    COL_WORD,
    parse_conjugations,
)
from portal.ui.bilingual import bilingual_button_label


def row_key(lesson: str, word: str) -> str:
    return hashlib.md5(f"{lesson}::{word}".encode()).hexdigest()[:12]


def split_usage_example(value: str) -> tuple[str, str]:
    lines = [line.strip() for line in str(value).splitlines() if line.strip()]
    hebrew_line = lines[0] if lines else ""
    english_line = ""
    for line in lines[1:]:
        if line.upper().startswith("EN:"):
            english_line = line[3:].strip()
            break
    if not english_line and len(lines) > 1:
        english_line = lines[1]
    return hebrew_line, english_line


def speak_button(word_text: str) -> None:
    safe_word = json.dumps(word_text)
    components.html(
        f"""
        <button class="w-9 h-9 rounded-full border border-slate-200 bg-white
                       hover:bg-indigo-50 cursor-pointer text-base"
          onclick='(() => {{
            const text = {safe_word};
            const u = new SpeechSynthesisUtterance(text);
            u.lang = /[\\u0590-\\u05FF]/.test(text) ? "he-IL" : "en-US";
            u.rate = 0.92;
            window.speechSynthesis.cancel();
            window.speechSynthesis.speak(u);
          }})()'>🔊</button>
        """,
        height=42,
        scrolling=False,
    )


def render_status_buttons(student: str, lesson: str, word: str, current: str) -> None:
    rk = row_key(lesson, word)
    cols = st.columns(3)
    options = [
        (STATUS_KNOWN, STATUS_LABELS_EN[STATUS_KNOWN], STATUS_LABELS_HE[STATUS_KNOWN], "known"),
        (STATUS_HALF, STATUS_LABELS_EN[STATUS_HALF], STATUS_LABELS_HE[STATUS_HALF], "half"),
        (STATUS_REVIEW, STATUS_LABELS_EN[STATUS_REVIEW], STATUS_LABELS_HE[STATUS_REVIEW], "review"),
    ]
    for col, (status_id, en, he, suffix) in zip(cols, options):
        with col:
            is_active = current == status_id
            if st.button(
                bilingual_button_label(en, he),
                key=f"st_{rk}_{suffix}",
                use_container_width=True,
                type="primary" if is_active else "secondary",
            ):
                if not is_active:
                    set_word_status(student, lesson, word, status_id)
                    st.rerun()


def render_vocab_row(
    student: str,
    row: pd.Series,
    progress_map: dict[tuple[str, str], str],
) -> None:
    lesson = str(row[COL_LESSON]).strip()
    word = str(row[COL_WORD]).strip()
    translit = str(row.get(COL_TRANSLITERATION, "")).strip()
    conjugations_raw = str(row.get(COL_CONJUGATIONS, "")).strip()
    current = progress_map.get((lesson, word), STATUS_UNSET)

    st.markdown('<div class="vocab-word-card">', unsafe_allow_html=True)

    top = st.columns([0.5, 0.1, 2.4])
    with top[0]:
        st.markdown(
            f'<span class="lesson-badge">Lesson {html.escape(lesson)} · שיעור</span>',
            unsafe_allow_html=True,
        )
    with top[1]:
        speak_button(word)
    with top[2]:
        render_status_buttons(student, lesson, word, current)

    word_html = f'<div class="word-cell hebrew-text" style="font-size:1.35rem;">{html.escape(word)}</div>'
    if translit:
        word_html += f'<div class="translit-text">{html.escape(translit)}</div>'
    st.markdown(word_html, unsafe_allow_html=True)

    st.markdown(
        f'<div class="hebrew-text" style="margin-top:0.5rem;color:#334155;">{html.escape(str(row[COL_TRANSLATION]))}</div>',
        unsafe_allow_html=True,
    )

    conj = parse_conjugations(conjugations_raw)
    if conj:
        parts = " · ".join(f"<b>{html.escape(k)}:</b> {html.escape(v)}" for k, v in conj.items())
        st.markdown(
            f'<div class="conj-block hebrew-text"><span class="portal-muted" style="font-size:0.75rem;">Verb · פועל</span><br/>{parts}</div>',
            unsafe_allow_html=True,
        )

    hebrew_ex, english_ex = split_usage_example(row[COL_USAGE])
    if hebrew_ex or english_ex:
        st.markdown(
            '<div class="usage-stack" style="margin-top:0.5rem;">'
            f'<div class="hebrew-text" style="font-size:0.9rem;">{html.escape(hebrew_ex)}</div>'
            f'<div class="english-text" style="font-size:0.9rem;">{html.escape(english_ex)}</div>'
            "</div>",
            unsafe_allow_html=True,
        )

    st.markdown("</div>", unsafe_allow_html=True)


def attach_status_column(df: pd.DataFrame, progress_map: dict[tuple[str, str], str]) -> pd.DataFrame:
    out = df.copy()
    statuses = []
    for _, row in out.iterrows():
        key = (str(row[COL_LESSON]).strip(), str(row[COL_WORD]).strip())
        statuses.append(progress_map.get(key, STATUS_UNSET))
    out["_status"] = statuses
    return out
