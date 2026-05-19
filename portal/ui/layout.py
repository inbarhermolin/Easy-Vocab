"""Portal shell layout."""

import html

import streamlit as st


def portal_shell_start() -> None:
    pass


def portal_shell_end() -> None:
    pass


def page_header(en: str, he: str, *, icon: str = "📚") -> None:
    st.markdown(
        f"""
        <header class="portal-header">
          <div style="display:flex;align-items:center;gap:12px;">
            <span style="font-size:2rem;">{icon}</span>
            <div>
              <h1>{html.escape(en)}</h1>
              <p class="portal-header-he">{html.escape(he)}</p>
            </div>
          </div>
        </header>
        """,
        unsafe_allow_html=True,
    )


def section_card_start() -> None:
    st.markdown('<section class="portal-section">', unsafe_allow_html=True)


def section_card_end() -> None:
    st.markdown("</section>", unsafe_allow_html=True)
