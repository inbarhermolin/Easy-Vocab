"""Student login — text input, bilingual UI."""

import html

import streamlit as st

from portal.data import format_error, refresh_all_data, resolve_canonical_student_name
from portal.models.vocabulary import COL_STUDENT
from portal.ui.bilingual import bi_caption, bi_title, bilingual_button_label
from portal.ui.layout import section_card_end, section_card_start


def render_login_screen() -> bool:
    section_card_start()
    bi_title("Welcome to your portal", "ברוכים הבאים לפורטל שלך", level=2)
    bi_caption(
        "Type your name to access your personal vocabulary dashboard.",
        "הקלד/י את שמך כדי להיכנס ללוח הבקרה האישי.",
    )

    with st.form("student_login_form", clear_on_submit=False):
        name = st.text_input(
            bilingual_button_label("Student name", "שם תלמיד"),
            placeholder="e.g. David Cohen",
            key="student_login_name",
        )
        submitted = st.form_submit_button(
            bilingual_button_label("Enter portal", "כניסה לפורטל"),
            use_container_width=True,
            type="primary",
        )
    section_card_end()

    if submitted:
        entered = (name or "").strip()
        if not entered:
            st.warning("Please enter your name · נא להזין שם")
            return False
        try:
            with st.spinner("Loading your data…"):
                refresh_all_data(force=True)
            canonical = resolve_canonical_student_name(entered)
            sheet_df = st.session_state.get("sheet_df")
            if sheet_df is not None and not sheet_df.empty and COL_STUDENT in sheet_df.columns:
                found = sheet_df[
                    sheet_df[COL_STUDENT].astype(str).str.strip().str.casefold()
                    == canonical.casefold()
                ]
                if found.empty:
                    st.warning(
                        "Name not found. Check spelling or ask your teacher. · השם לא נמצא."
                    )
                    return False
            st.session_state["active_student_name"] = canonical
            st.session_state["logged_in"] = True
            st.rerun()
        except Exception as exc:
            st.error(f"Error loading data · שגיאה: {format_error(exc)}")
            return False

    return bool(st.session_state.get("logged_in") and st.session_state.get("active_student_name"))


def render_logged_in_header() -> None:
    safe_name = html.escape(st.session_state.get("active_student_name", ""))
    col_title, col_logout = st.columns([4, 1])
    with col_title:
        st.markdown(
            f"""
            <div class="portal-user-card">
              <p class="portal-user-label">Signed in as · מחובר/ת</p>
              <p class="portal-user-name">{safe_name}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_logout:
        if st.button(
            bilingual_button_label("Log out", "יציאה"),
            use_container_width=True,
            key="logout_button",
        ):
            for key in (
                "active_student_name",
                "logged_in",
                "sheet_df",
                "progress_df",
                "sheet_signature",
                "progress_signature",
            ):
                st.session_state.pop(key, None)
            st.rerun()
