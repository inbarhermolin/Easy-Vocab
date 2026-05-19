"""Bilingual UI helpers — explicit CSS classes (no Tailwind utilities)."""

from __future__ import annotations

import html

import streamlit as st


def bi(en: str, he: str, *, block: bool = False) -> str:
    display = "block" if block else "inline"
    return (
        f'<span style="display:{display};">'
        f'<span class="bi-en" style="font-weight:600;color:#1e293b;">{html.escape(en)}</span> '
        f'<span class="bi-he portal-muted">{html.escape(he)}</span>'
        f"</span>"
    )


def bi_title(en: str, he: str, *, level: int = 2) -> None:
    st.markdown(
        f'<h{level} class="bi-heading">{html.escape(en)} '
        f'<span class="bi-heading-he">· {html.escape(he)}</span></h{level}>',
        unsafe_allow_html=True,
    )


def bi_caption(en: str, he: str) -> None:
    st.markdown(
        f'<p class="bi-caption">{html.escape(en)} · <span class="portal-muted">{html.escape(he)}</span></p>',
        unsafe_allow_html=True,
    )


def bi_label(en: str, he: str) -> str:
    return bi(en, he)


def bi_block(en: str, he: str) -> None:
    st.markdown(bi(en, he, block=True), unsafe_allow_html=True)


def bilingual_button_label(en: str, he: str) -> str:
    return f"{en} · {he}"
