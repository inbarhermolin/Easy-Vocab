"""Tap-to-match Hebrew words with English translations."""

import random

import streamlit as st

from portal.models.vocabulary import COL_TRANSLATION, COL_WORD
from portal.ui.bilingual import bilingual_button_label
from portal.views.games._deck import load_game_deck


def _start_round(df, pair_count: int = 4) -> None:
    sample = df.sample(n=min(pair_count, len(df)), random_state=st.session_state.get("games_seed", 0))
    pairs = [
        {
            "id": i,
            "lesson": str(r["Lesson"]).strip(),
            "word": str(r[COL_WORD]).strip(),
            "translation": str(r[COL_TRANSLATION]).strip(),
        }
        for i, (_, r) in enumerate(sample.iterrows())
    ]
    st.session_state["match_pairs"] = pairs
    st.session_state["match_matched"] = []
    st.session_state["match_selected_he"] = None
    st.session_state["match_feedback"] = ""


def render_matching(student: str) -> None:
    df = load_game_deck(student, min_words=4)
    if df is None:
        st.warning("Need 4+ words · צריך לפחות 4 מילים")
        return

    if st.button(bilingual_button_label("New round", "סיבוב חדש"), key="match_new_round"):
        st.session_state["games_seed"] = st.session_state.get("games_seed", 0) + 1
        _start_round(df)
        st.rerun()

    if "match_pairs" not in st.session_state:
        _start_round(df)

    pairs = st.session_state["match_pairs"]
    matched: set[int] = set(st.session_state.get("match_matched", []))
    selected_he = st.session_state.get("match_selected_he")

    if st.session_state.get("match_feedback"):
        st.info(st.session_state["match_feedback"])

    if len(matched) == len(pairs):
        st.success("All matched! · כל הזוגות הותאמו!")
        return

    st.markdown(
        "**Tap Hebrew, then translation** · "
        '<span class="portal-muted">בחר/י עברית ואז תרגום</span>',
        unsafe_allow_html=True,
    )

    he_order = [p for p in pairs if p["id"] not in matched]
    random.Random(7).shuffle(he_order)
    en_order = [p for p in pairs if p["id"] not in matched]
    random.Random(11).shuffle(en_order)

    left, right = st.columns(2)
    with left:
        st.markdown(f"##### {bilingual_button_label('Hebrew', 'עברית')}")
        for p in he_order:
            label = f"▸ {p['word']}" if p["id"] == selected_he else p["word"]
            if st.button(label, key=f"match_he_{p['id']}", use_container_width=True):
                st.session_state["match_selected_he"] = p["id"]
                st.session_state["match_feedback"] = ""
                st.rerun()

    with right:
        st.markdown(f"##### {bilingual_button_label('Translation', 'תרגום')}")
        if selected_he is None:
            st.caption("Select Hebrew first · בחר/י עברית")
        for p in en_order:
            if st.button(
                p["translation"][:80],
                key=f"match_en_{p['id']}",
                use_container_width=True,
                disabled=selected_he is None,
            ):
                he_pair = next(x for x in pairs if x["id"] == selected_he)
                if p["id"] == selected_he:
                    matched.add(selected_he)
                    st.session_state["match_matched"] = list(matched)
                    st.session_state["match_selected_he"] = None
                    st.session_state["match_feedback"] = f"Correct! · נכון! {he_pair['word']}"
                else:
                    st.session_state["match_feedback"] = "Try again · נסה שוב"
                st.rerun()
