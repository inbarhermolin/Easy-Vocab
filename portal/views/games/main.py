"""Mini-games hub — bilingual."""

import streamlit as st

from portal.ui.bilingual import bi_title, bilingual_button_label
from portal.ui.layout import section_card_end, section_card_start
from portal.views.games.flashcards import render_flashcards
from portal.views.games.matching import render_matching
from portal.views.games.quiz import render_quiz


def render_games(student: str) -> None:
    section_card_start()
    bi_title("Mini-Games", "משחקי תרגול")
    mode = st.radio(
        bilingual_button_label("Choose a game", "בחר משחק"),
        [
            bilingual_button_label("Flashcards", "כרטיסיות"),
            bilingual_button_label("Word matching", "התאמת מילים"),
            bilingual_button_label("Multiple choice", "רב־ברירה"),
        ],
        horizontal=True,
        key="games_sub_mode",
    )
    section_card_end()

    if "Flashcards" in mode or "כרטיסיות" in mode:
        render_flashcards(student)
    elif "matching" in mode.lower() or "התאמה" in mode:
        render_matching(student)
    else:
        render_quiz(student)
