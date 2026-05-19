"""
EasyVocab Student Portal — main entry point.
"""

import streamlit as st
from streamlit_autorefresh import st_autorefresh

from portal.components.login import render_logged_in_header, render_login_screen
from portal.components.navigation import render_bottom_navigation, render_sidebar_refresh_controls
from portal.config import NAV_DASHBOARD, NAV_GAMES, NAV_VOCABULARY, PAGE_ICON, PAGE_TITLE
from portal.data import format_error, refresh_all_data
from portal.session import require_session_defaults
from portal.styles import inject_global_styles
from portal.ui.layout import page_header, portal_shell_end, portal_shell_start
from portal.views.admin import render_admin_panel
from portal.views.dashboard import render_dashboard
from portal.views.games.main import render_games
from portal.views.vocabulary import render_vocabulary

st.set_page_config(
    page_title=PAGE_TITLE,
    page_icon=PAGE_ICON,
    layout="wide",
    initial_sidebar_state="collapsed",
)

inject_global_styles()
require_session_defaults()

portal_shell_start()
page_header("Student Portal", "פורטל תלמיד", icon="📚")

if not st.session_state.get("logged_in"):
    render_login_screen()
    portal_shell_end()
    st.stop()

if st.session_state.get("auto_sync", True):
    st_autorefresh(interval=30_000, key="portal_auto_sync")

render_logged_in_header()

student = st.session_state["active_student_name"]
if st.session_state.get("sheet_df") is None:
    try:
        refresh_all_data(force=True)
    except Exception as exc:
        st.error(f"Could not load data · לא ניתן לטעון: {format_error(exc)}")
        portal_shell_end()
        st.stop()

tab = st.session_state.get("portal_tab", NAV_DASHBOARD)

if tab == NAV_DASHBOARD:
    render_dashboard(student)
elif tab == NAV_VOCABULARY:
    render_vocabulary(student)
elif tab == NAV_GAMES:
    render_games(student)

render_sidebar_refresh_controls()

with st.container():
    render_bottom_navigation()

render_admin_panel()
portal_shell_end()
