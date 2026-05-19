"""Multiple-choice quiz — bilingual."""

import html
import random

import streamlit as st

from portal.models.vocabulary import COL_TRANSLATION, COL_WORD
from portal.ui.bilingual import bilingual_button_label
from portal.views.games._deck import load_game_deck


def _new_question(df) -> None:
    rng = random.Random(st.session_state.get("quiz_q", 0))
    idx = rng.randrange(len(df))
    row = df.iloc[idx]
    correct = str(row[COL_TRANSLATION]).strip()
    others = df[df.index != idx][COL_TRANSLATION].astype(str).str.strip().tolist()
    rng.shuffle(others)
    options = [correct] + [o for o in others if o and o != correct][:3]
    while len(options) < 4 and others:
        extra = others.pop()
        if extra not in options:
            options.append(extra)
    rng.shuffle(options)
    st.session_state["quiz_row_idx"] = idx
    st.session_state["quiz_options"] = options[:4]
    st.session_state["quiz_answered"] = False
    st.session_state["quiz_last_correct"] = None


def render_quiz(student: str) -> None:
    df = load_game_deck(student, min_words=4)
    if df is None:
        st.warning("Need 4+ words · צריך 4 מילים")
        return

    st.session_state.setdefault("quiz_score", 0)
    st.session_state.setdefault("quiz_total", 0)
    st.session_state.setdefault("quiz_q", 0)

    if "quiz_row_idx" not in st.session_state:
        _new_question(df)

    row = df.iloc[st.session_state["quiz_row_idx"]]
    word = str(row[COL_WORD]).strip()
    correct = str(row[COL_TRANSLATION]).strip()
    options = st.session_state["quiz_options"]

    st.metric(
        bilingual_button_label("Score", "ניקוד"),
        f"{st.session_state['quiz_score']} / {st.session_state['quiz_total']}",
    )

    st.markdown(
        f'<div class="flashcard"><div class="flashcard-inner hebrew-text">{html.escape(word)}</div></div>',
        unsafe_allow_html=True,
    )
    st.caption("Pick the correct translation · בחר/י את התרגום הנכון")

    if st.session_state.get("quiz_answered"):
        if st.session_state.get("quiz_last_correct"):
            st.success("Correct! · נכון!")
        else:
            st.error(f"Answer: {correct} · התשובה: {correct}")
        if st.button(bilingual_button_label("Next question", "שאלה הבאה"), key="quiz_next", use_container_width=True):
            st.session_state["quiz_q"] += 1
            _new_question(df)
            st.rerun()
        return

    cols = st.columns(2)
    for i, opt in enumerate(options):
        with cols[i % 2]:
            if st.button(opt[:120], key=f"quiz_opt_{i}", use_container_width=True):
                st.session_state["quiz_total"] += 1
                is_correct = opt == correct
                st.session_state["quiz_last_correct"] = is_correct
                if is_correct:
                    st.session_state["quiz_score"] += 1
                st.session_state["quiz_answered"] = True
                st.rerun()
