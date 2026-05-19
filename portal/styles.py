"""Global design system — explicit CSS (no Tailwind dependency for Streamlit HTML)."""

import streamlit as st

from portal.config import COLOR_ACCENT, COLOR_BG, COLOR_PRIMARY


def inject_global_styles() -> None:
    st.markdown(
        f"""
        <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Assistant:wght@400;600;700&display=swap" rel="stylesheet">
        <style>
        /* ===== Force readable text (fixes white-on-white) ===== */
        :root {{
            --text-color: #1e293b !important;
            --primary-color: {COLOR_PRIMARY} !important;
        }}
        html, body, .stApp, [data-testid="stAppViewContainer"] {{
            font-family: "Plus Jakarta Sans", "Assistant", "Heebo", sans-serif !important;
            color: #1e293b !important;
            background-color: {COLOR_BG} !important;
        }}
        [data-testid="stAppViewContainer"] {{
            background: linear-gradient(180deg, #f8fafc 0%, #f1f5f9 100%) !important;
        }}
        .block-container {{
            max-width: 72rem;
            padding-top: 1rem;
            padding-bottom: 6rem;
        }}
        /* All Streamlit text widgets */
        h1, h2, h3, h4, h5, h6,
        p, label, span, li, div,
        [data-testid="stMarkdown"] p,
        [data-testid="stMarkdown"] h1,
        [data-testid="stMarkdown"] h2,
        [data-testid="stMarkdown"] h3,
        [data-testid="stMarkdown"] strong,
        [data-testid="stMarkdown"] li,
        .stCaption, [data-testid="stWidgetLabel"] p {{
            color: #1e293b !important;
        }}
        [data-testid="stMarkdown"] a {{
            color: {COLOR_PRIMARY} !important;
        }}
        /* Muted / secondary text */
        .portal-muted, .bi-he, .bi-caption {{
            color: #64748b !important;
        }}
        .bi-en, .bi-heading, .portal-title-en {{
            color: #1e293b !important;
        }}
        /* ===== Portal components ===== */
        .portal-header {{
            background: linear-gradient(135deg, #6366f1 0%, #14b8a6 100%);
            border-radius: 1rem;
            padding: 1.25rem 1.5rem;
            margin-bottom: 1.25rem;
            box-shadow: 0 8px 24px rgba(99, 102, 241, 0.25);
        }}
        .portal-header h1 {{
            color: #ffffff !important;
            font-size: 1.75rem;
            font-weight: 700;
            margin: 0;
        }}
        .portal-header .portal-header-he {{
            color: rgba(255,255,255,0.9) !important;
            font-size: 0.9rem;
            margin: 0.25rem 0 0 0;
        }}
        .portal-card {{
            background: #ffffff !important;
            border-radius: 1rem;
            border: 1px solid #e2e8f0;
            box-shadow: 0 2px 12px rgba(15, 23, 42, 0.06);
        }}
        .portal-section {{
            background: #ffffff;
            border-radius: 1rem;
            border: 1px solid #e2e8f0;
            box-shadow: 0 2px 12px rgba(15, 23, 42, 0.06);
            padding: 1.25rem 1.5rem;
            margin-bottom: 1rem;
        }}
        .portal-metric {{
            background: #ffffff;
            border-radius: 1rem;
            border: 1px solid #e2e8f0;
            padding: 1rem 1.1rem;
            box-shadow: 0 1px 4px rgba(15,23,42,0.05);
            min-height: 100px;
        }}
        .portal-metric-value {{
            font-size: 1.75rem;
            font-weight: 700;
            color: {COLOR_PRIMARY} !important;
            line-height: 1.2;
        }}
        .portal-metric-en {{
            font-size: 0.95rem;
            font-weight: 600;
            color: #1e293b !important;
            margin-top: 0.35rem;
        }}
        .portal-metric-he {{
            font-size: 0.8rem;
            color: #64748b !important;
        }}
        .portal-user-card {{
            background: #ffffff;
            border-radius: 1rem;
            border: 1px solid #e2e8f0;
            padding: 1rem 1.25rem;
            margin-bottom: 1rem;
        }}
        .portal-user-label {{
            font-size: 0.85rem;
            color: #64748b !important;
        }}
        .portal-user-name {{
            font-size: 1.35rem;
            font-weight: 700;
            color: #1e293b !important;
        }}
        .bi-heading {{
            font-size: 1.5rem;
            font-weight: 700;
            color: #1e293b !important;
            margin: 0 0 0.25rem 0;
        }}
        .bi-heading-he {{
            font-size: 1rem;
            font-weight: 400;
            color: #64748b !important;
        }}
        .bi-caption {{
            font-size: 0.9rem;
            color: #64748b !important;
            margin: 0 0 1rem 0;
        }}
        .hebrew-text {{
            direction: rtl;
            text-align: right;
            unicode-bidi: plaintext;
        }}
        .english-text {{
            direction: ltr;
            color: #64748b !important;
            margin-top: 0.35rem;
        }}
        .word-cell {{
            font-size: 1.15rem;
            font-weight: 700;
            color: {COLOR_PRIMARY} !important;
        }}
        .lesson-badge {{
            display: inline-block;
            padding: 0.2rem 0.6rem;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 600;
            background: #eef2ff;
            color: #4f46e5 !important;
        }}
        .translit-text {{
            font-size: 0.95rem;
            color: #64748b !important;
            font-style: italic;
        }}
        .conj-block {{
            margin-top: 0.5rem;
            padding: 0.5rem 0.75rem;
            background: #f0fdfa;
            border-radius: 0.5rem;
            color: #1e293b !important;
        }}
        .vocab-word-card {{
            background: #fff;
            border-radius: 1rem;
            padding: 1rem;
            margin-bottom: 0.75rem;
            border: 1px solid #e2e8f0;
        }}
        .flashcard {{
            background: #fff;
            border: 2px solid #c7d2fe;
            border-radius: 1.25rem;
            padding: 2rem;
            min-height: 140px;
            text-align: center;
            box-shadow: 0 4px 20px rgba(99,102,241,0.12);
        }}
        .flashcard-inner {{
            font-size: 1.6rem;
            font-weight: 700;
            color: #1e293b !important;
        }}
        .bottom-nav-wrap {{
            background: rgba(255,255,255,0.95);
            border-top: 1px solid #e2e8f0;
            padding: 0.5rem 0;
            margin-top: 1rem;
        }}
        /* Inputs */
        [data-testid="stTextInput"] input {{
            background: #ffffff !important;
            color: #1e293b !important;
            border: 1px solid #cbd5e1 !important;
            border-radius: 0.75rem !important;
        }}
        [data-testid="stTextInput"] input::placeholder {{
            color: #94a3b8 !important;
        }}
        /* Buttons */
        .stButton > button {{
            border-radius: 0.75rem !important;
            font-weight: 600 !important;
            color: #1e293b !important;
        }}
        .stButton > button[kind="primary"] {{
            background: linear-gradient(135deg, #6366f1, #0d9488) !important;
            color: #ffffff !important;
            border: none !important;
        }}
        .stButton > button[kind="secondary"] {{
            background: #ffffff !important;
            color: #1e293b !important;
            border: 1px solid #cbd5e1 !important;
        }}
        div[data-testid="stSidebar"] {{
            background: #ffffff !important;
        }}
        div[data-testid="stSidebar"] * {{
            color: #1e293b !important;
        }}
        #MainMenu, footer {{ visibility: hidden; }}
        header[data-testid="stHeader"] {{ background: transparent; }}
        </style>
        """,
        unsafe_allow_html=True,
    )
