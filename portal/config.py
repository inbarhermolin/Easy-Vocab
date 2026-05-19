"""Shared constants for the Student Portal."""

from portal.models.vocabulary import VOCAB_COLUMNS  # noqa: F401 — re-export

PAGE_TITLE = "Student Portal — EasyVocab | פורטל תלמיד"
PAGE_ICON = "📚"

# Navigation tab ids
NAV_DASHBOARD = "dashboard"
NAV_VOCABULARY = "vocabulary"
NAV_GAMES = "games"

# (tab_id, icon, English label, Hebrew label)
NAV_OPTIONS: list[tuple[str, str, str, str]] = [
    (NAV_DASHBOARD, "🏠", "Dashboard", "לוח בקרה"),
    (NAV_VOCABULARY, "📖", "Vocabulary", "אוצר מילים"),
    (NAV_GAMES, "🎮", "Mini-Games", "משחקי תרגול"),
]

# Self-assessment statuses (stored in progress sheet)
STATUS_KNOWN = "known"
STATUS_HALF = "half"
STATUS_REVIEW = "review"
STATUS_UNSET = "unset"

STATUS_LABELS_EN: dict[str, str] = {
    STATUS_KNOWN: "Known",
    STATUS_HALF: "Half-Half",
    STATUS_REVIEW: "Needs Review",
    STATUS_UNSET: "Not rated",
}

STATUS_LABELS_HE: dict[str, str] = {
    STATUS_KNOWN: "מכיר",
    STATUS_HALF: "חצי חצי",
    STATUS_REVIEW: "צריך עוד חזרה",
    STATUS_UNSET: "לא סווג",
}

STATUS_FILTER_OPTIONS: list[tuple[str, str, str]] = [
    ("all", "All", "הכל"),
    (STATUS_KNOWN, STATUS_LABELS_EN[STATUS_KNOWN], STATUS_LABELS_HE[STATUS_KNOWN]),
    (STATUS_HALF, STATUS_LABELS_EN[STATUS_HALF], STATUS_LABELS_HE[STATUS_HALF]),
    (STATUS_REVIEW, STATUS_LABELS_EN[STATUS_REVIEW], STATUS_LABELS_HE[STATUS_REVIEW]),
    (STATUS_UNSET, STATUS_LABELS_EN[STATUS_UNSET], STATUS_LABELS_HE[STATUS_UNSET]),
]

PROGRESS_COLUMNS = [
    "Student Name",
    "Lesson",
    "Word",
    "Status",
    "Updated At",
]

PROGRESS_WORKSHEET_NAME = "StudentProgress"

# Design tokens (mirror Tailwind palette)
COLOR_PRIMARY = "#6366f1"  # indigo-500
COLOR_ACCENT = "#14b8a6"  # teal-500
COLOR_BG = "#f8fafc"  # slate-50
