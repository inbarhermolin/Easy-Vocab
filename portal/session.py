"""Session state defaults for the portal."""

import streamlit as st

from portal.config import NAV_DASHBOARD


def require_session_defaults() -> None:
    st.session_state.setdefault("active_student_name", "")
    st.session_state.setdefault("portal_tab", NAV_DASHBOARD)
    st.session_state.setdefault("sheet_df", None)
    st.session_state.setdefault("progress_df", None)
    st.session_state.setdefault("sheet_signature", None)
    st.session_state.setdefault("progress_signature", None)
    st.session_state.setdefault("last_loaded_at", None)
    st.session_state.setdefault("append_notice", "")
    st.session_state.setdefault("logged_in", False)
    st.session_state.setdefault("vocab_sort_mode", "lesson_desc")
