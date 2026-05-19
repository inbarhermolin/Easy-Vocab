"""Vocabulary list — bilingual UI, sort toggle, status filters."""

import streamlit as st

from portal.config import STATUS_FILTER_OPTIONS
from portal.data import get_student_progress_map, get_student_vocabulary
from portal.models.vocabulary import SORT_ALPHABETICAL, SORT_LESSON_DESC
from portal.ui.bilingual import bi_caption, bi_title, bilingual_button_label
from portal.ui.layout import section_card_end, section_card_start
from portal.utils.vocab_display import attach_status_column, render_vocab_row


def render_vocabulary(student: str) -> None:
    section_card_start()
    bi_title("Vocabulary", "אוצר מילים")
    bi_caption(
        "Newest lessons first by default. Mark each word to track your progress.",
        "ממוין לפי שיעור (חדש לישן). סמן/י כל מילה לעקוב אחרי ההתקדמות.",
    )

    sort_choice = st.radio(
        bilingual_button_label("Sort by", "מיון"),
        [
            bilingual_button_label("Lesson (newest first)", "שיעור (חדש לישן)"),
            bilingual_button_label("Alphabetical (א–ת)", "אלפביתי"),
        ],
        horizontal=True,
        key="vocab_sort_radio",
    )
    sort_mode = SORT_ALPHABETICAL if "Alphabetical" in sort_choice else SORT_LESSON_DESC
    st.session_state["vocab_sort_mode"] = sort_mode

    vocab_df = get_student_vocabulary(student, sort_mode)
    if vocab_df.empty:
        st.warning("No words found · לא נמצאו מילים")
        section_card_end()
        return

    progress_map = get_student_progress_map(student)
    vocab_df = attach_status_column(vocab_df, progress_map)

    filter_labels = [
        bilingual_button_label(en, he) for _, en, he in STATUS_FILTER_OPTIONS
    ]
    filter_ids = [fid for fid, _, _ in STATUS_FILTER_OPTIONS]
    selected = st.radio(
        bilingual_button_label("Filter by status", "סינון לפי סטטוס"),
        filter_labels,
        horizontal=True,
        key="vocab_status_filter",
    )
    status_filter = filter_ids[filter_labels.index(selected)]

    if status_filter != "all":
        vocab_df = vocab_df[vocab_df["_status"] == status_filter]

    total_rows = len(vocab_df)
    if total_rows == 0:
        st.info("No words in this category · אין מילים בסטטוס זה")
        section_card_end()
        return

    page_size = st.selectbox(
        bilingual_button_label("Words per page", "מילים בעמוד"),
        [10, 20, 30, 50],
        index=1,
        key="vocab_page_size",
    )
    total_pages = max(1, (total_rows + page_size - 1) // page_size)
    current_page = st.number_input(
        bilingual_button_label("Page", "עמוד"),
        min_value=1,
        max_value=total_pages,
        value=min(st.session_state.get("vocab_page_number", 1), total_pages),
        step=1,
        key="vocab_page_number",
    )
    start = (current_page - 1) * page_size
    page_df = vocab_df.iloc[start : start + page_size]

    st.success(
        f"Showing {len(page_df)} of {total_rows} words (page {current_page}/{total_pages}) "
        f"· מציג {len(page_df)} מתוך {total_rows}"
    )

    for _, row in page_df.drop(columns=["_status"]).iterrows():
        render_vocab_row(student, row, progress_map)

    section_card_end()
