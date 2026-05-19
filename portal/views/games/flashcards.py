"""Flashcard game — flip Hebrew/translation, transliteration, mark status."""

import html

import streamlit as st

from portal.config import STATUS_HALF, STATUS_KNOWN, STATUS_REVIEW
from portal.data import set_word_status
from portal.models.vocabulary import COL_LESSON, COL_TRANSLATION, COL_TRANSLITERATION, COL_WORD
from portal.ui.bilingual import bilingual_button_label
from portal.views.games._deck import load_game_deck, shuffle_deck


def _advance(pos: int, order: list) -> None:
    st.session_state["fc_pos"] = (pos + 1) % len(order)
    st.session_state["fc_flipped"] = False
    st.rerun()


def render_flashcards(student: str) -> None:
    df = load_game_deck(student, min_words=1)
    if df is None or len(df) < 1:
        st.warning("Need at least one word · צריך לפחות מילה אחת")
        return

    if st.button(bilingual_button_label("Shuffle", "ערבב"), key="fc_reshuffle"):
        st.session_state["fc_order"] = shuffle_deck(df)
        st.session_state["fc_pos"] = 0
        st.session_state["fc_flipped"] = False
        st.session_state["games_seed"] = st.session_state.get("games_seed", 42) + 1
        st.rerun()

    st.session_state.setdefault("fc_order", shuffle_deck(df))
    st.session_state.setdefault("fc_pos", 0)
    st.session_state.setdefault("fc_flipped", False)

    order = st.session_state["fc_order"]
    pos = st.session_state["fc_pos"] % len(order)
    row = df.iloc[order[pos]]
    lesson = str(row[COL_LESSON]).strip()
    word = str(row[COL_WORD]).strip()
    translit = str(row.get(COL_TRANSLITERATION, "")).strip()
    translation = str(row[COL_TRANSLATION]).strip()

    st.caption(f"Card {pos + 1} of {len(order)} · כרטיס {pos + 1} מתוך {len(order)}")

    if st.session_state["fc_flipped"]:
        face_html = f'<div class="flashcard-inner">{html.escape(translation)}</div>'
    else:
        translit_html = (
            f'<div class="translit-text mt-2">{html.escape(translit)}</div>' if translit else ""
        )
        face_html = (
            f'<div class="flashcard-inner hebrew-text">{html.escape(word)}</div>{translit_html}'
        )

    st.markdown(f'<div class="flashcard">{face_html}</div>', unsafe_allow_html=True)

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        if st.button(bilingual_button_label("Flip", "הפוך"), use_container_width=True, key="fc_flip"):
            st.session_state["fc_flipped"] = not st.session_state["fc_flipped"]
            st.rerun()
    with c2:
        if st.button(bilingual_button_label("Known", "מכיר"), use_container_width=True, key="fc_known"):
            set_word_status(student, lesson, word, STATUS_KNOWN)
            _advance(pos, order)
    with c3:
        if st.button(bilingual_button_label("Half", "חצי"), use_container_width=True, key="fc_half"):
            set_word_status(student, lesson, word, STATUS_HALF)
            _advance(pos, order)
    with c4:
        if st.button(bilingual_button_label("Review", "חזרה"), use_container_width=True, key="fc_review"):
            set_word_status(student, lesson, word, STATUS_REVIEW)
            _advance(pos, order)
    with c5:
        if st.button(bilingual_button_label("Next", "הבא"), use_container_width=True, key="fc_next"):
            _advance(pos, order)
