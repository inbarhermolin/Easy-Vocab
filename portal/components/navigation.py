"""Bottom navigation — bilingual labels, modern styling."""

import streamlit as st

from portal.config import NAV_DASHBOARD, NAV_OPTIONS
from portal.data import format_error, refresh_all_data
from portal.ui.bilingual import bilingual_button_label


def render_bottom_navigation() -> str:
    current = st.session_state.get("portal_tab", NAV_DASHBOARD)
    selected = current

    st.markdown('<div class="bottom-nav-wrap">', unsafe_allow_html=True)
    cols = st.columns(len(NAV_OPTIONS))
    for col, (tab_id, icon, en, he) in zip(cols, NAV_OPTIONS):
        label = bilingual_button_label(f"{icon} {en}", he)
        with col:
            if col.button(
                label,
                key=f"nav_btn_{tab_id}",
                use_container_width=True,
                type="primary" if tab_id == current else "secondary",
            ):
                selected = tab_id
    st.markdown("</div>", unsafe_allow_html=True)

    if selected != current:
        st.session_state["portal_tab"] = selected
        st.rerun()

    return st.session_state.get("portal_tab", NAV_DASHBOARD)


def render_sidebar_refresh_controls() -> None:
    refresh_col, time_col = st.columns([1, 2])
    with refresh_col:
        if st.button(
            bilingual_button_label("Refresh", "רענון"),
            use_container_width=True,
            key="portal_refresh",
        ):
            try:
                with st.spinner("Refreshing…"):
                    refresh_all_data(force=True)
                st.toast("Data updated", icon="✅")
            except Exception as exc:
                st.error(format_error(exc))
    with time_col:
        last = st.session_state.get("last_loaded_at") or "—"
        st.caption(f"Last updated · עודכן: {last}")
