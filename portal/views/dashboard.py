"""Dashboard — stats and charts, bilingual."""

import html

import pandas as pd
import streamlit as st

from portal.config import (
    STATUS_HALF,
    STATUS_KNOWN,
    STATUS_LABELS_EN,
    STATUS_LABELS_HE,
    STATUS_REVIEW,
    STATUS_UNSET,
)
from portal.data import get_student_vocabulary
from portal.data.stats import compute_dashboard_stats
from portal.ui.bilingual import bi_caption, bi_title
from portal.ui.layout import section_card_end, section_card_start


def _metric_html(en: str, he: str, value: str | int, emoji: str) -> str:
    return f"""
    <div class="portal-metric">
      <div class="portal-metric-value">{emoji} {html.escape(str(value))}</div>
      <div class="portal-metric-en">{html.escape(en)}</div>
      <div class="portal-metric-he">{html.escape(he)}</div>
    </div>
    """


def render_dashboard(student: str) -> None:
    section_card_start()
    bi_title("Dashboard", "לוח בקרה")
    bi_caption("Your learning progress at a glance.", "סקירה מהירה של ההתקדמות שלך.")

    vocab_df = get_student_vocabulary(student)
    if vocab_df.empty:
        st.warning("No words found · לא נמצאו מילים")
        section_card_end()
        return

    stats = compute_dashboard_stats(student, vocab_df)
    c1, c2, c3, c4 = st.columns(4)
    metrics = [
        (c1, "Lessons learned", "שיעורים", stats["total_lessons"], "📚"),
        (c2, "Total words", "מילים", stats["total_words"], "📝"),
        (c3, "Learning streak", "רצף ימים", stats["learning_streak"], "🔥"),
        (c4, "Words known", "מילים מוכרות", stats["status_counts"].get(STATUS_KNOWN, 0), "✅"),
    ]
    for col, en, he, val, emoji in metrics:
        with col:
            st.markdown(_metric_html(en, he, val, emoji), unsafe_allow_html=True)

    st.markdown("---")
    st.markdown(
        '<p style="font-weight:600;color:#1e293b;margin:1rem 0 0.5rem;">'
        "Mastery breakdown · "
        '<span class="portal-muted">פירוט רמת שליטה</span></p>',
        unsafe_allow_html=True,
    )

    counts = stats["status_counts"]
    chart_df = pd.DataFrame(
        {
            "Status": [
                f"{STATUS_LABELS_EN[STATUS_KNOWN]} / {STATUS_LABELS_HE[STATUS_KNOWN]}",
                f"{STATUS_LABELS_EN[STATUS_HALF]} / {STATUS_LABELS_HE[STATUS_HALF]}",
                f"{STATUS_LABELS_EN[STATUS_REVIEW]} / {STATUS_LABELS_HE[STATUS_REVIEW]}",
                f"{STATUS_LABELS_EN[STATUS_UNSET]} / {STATUS_LABELS_HE[STATUS_UNSET]}",
            ],
            "Words": [
                counts.get(STATUS_KNOWN, 0),
                counts.get(STATUS_HALF, 0),
                counts.get(STATUS_REVIEW, 0),
                counts.get(STATUS_UNSET, 0),
            ],
        }
    )

    left, right = st.columns([1.2, 1])
    with left:
        st.bar_chart(chart_df, x="Status", y="Words", height=320)
    with right:
        total = max(stats["total_words"], 1)
        for status_key, en, he in (
            (STATUS_KNOWN, STATUS_LABELS_EN[STATUS_KNOWN], STATUS_LABELS_HE[STATUS_KNOWN]),
            (STATUS_HALF, STATUS_LABELS_EN[STATUS_HALF], STATUS_LABELS_HE[STATUS_HALF]),
            (STATUS_REVIEW, STATUS_LABELS_EN[STATUS_REVIEW], STATUS_LABELS_HE[STATUS_REVIEW]),
            (STATUS_UNSET, STATUS_LABELS_EN[STATUS_UNSET], STATUS_LABELS_HE[STATUS_UNSET]),
        ):
            n = counts.get(status_key, 0)
            pct = round(100 * n / total)
            st.progress(min(pct / 100, 1.0), text=f"{en} · {he}: {n} ({pct}%)")

    if stats["activity_dates"]:
        st.caption("Recent activity · פעילות אחרונה")
        activity_df = pd.DataFrame(
            {"Date": stats["activity_dates"], "Activity": [1] * len(stats["activity_dates"])}
        )
        st.line_chart(activity_df, x="Date", y="Activity", height=200)
    else:
        st.info(
            "Rate words in Vocabulary to build your streak. "
            "· סמן/י מילים ברשימה כדי לעקוב אחרי הרצף."
        )

    section_card_end()
