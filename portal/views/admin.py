"""Teacher sidebar — bilingual labels, new fields, bulk upload."""

from __future__ import annotations

import json
import os
import re
import time

import google.generativeai as genai
import streamlit as st
from google.api_core.exceptions import ResourceExhausted
from streamlit_autorefresh import st_autorefresh

from portal.data import append_word_row, append_words_bulk, format_error, refresh_all_data, word_exists_for_student
from portal.models.vocabulary import COL_STUDENT, VOCAB_COLUMNS
from portal.ui.bilingual import bilingual_button_label


def _resolve_gemini_model_name(api_key: str, preferred_model: str | None) -> str:
    cached = st.session_state.get("gemini_model_name")
    if cached:
        return cached
    genai.configure(api_key=api_key)
    generation_models = [
        m
        for m in genai.list_models()
        if "generateContent" in (m.supported_generation_methods or [])
    ]
    if not generation_models:
        raise RuntimeError("No Gemini models available.")
    selected = generation_models[0].name
    if preferred_model:
        pn = preferred_model.replace("models/", "")
        for m in generation_models:
            if preferred_model in (m.name, m.name.replace("models/", "")) or pn in m.name:
                selected = m.name
                break
    st.session_state["gemini_model_name"] = selected
    return selected


def generate_vocab_with_ai(word: str) -> tuple[str, str]:
    ai_cfg = st.secrets.get("ai", {})
    api_key = ai_cfg.get("gemini_api_key") or os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Configure [ai].gemini_api_key in secrets.toml")
    prompt = (
        "Return strict JSON with keys translation_definition and usage_example. "
        "usage_example: Hebrew sentence, then EN: English line."
    )
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(_resolve_gemini_model_name(api_key, ai_cfg.get("model")))
    response = model.generate_content(f"{prompt}\n\nWord: {word}", generation_config={"temperature": 0.3})
    content = (response.text or "").strip().strip("`").replace("json\n", "", 1)
    parsed = json.loads(content)
    return parsed.get("translation_definition", "").strip(), parsed.get("usage_example", "").strip()


def _extract_wait_seconds(error_text: str) -> int | None:
    for pattern in (r"seconds:\s*(\d+)", r"retry in\s*(\d+)", r"(\d+)\s*second"):
        if m := re.search(pattern, error_text.lower()):
            try:
                return int(m.group(1))
            except ValueError:
                pass
    return None


def _parse_bulk_lines(text: str, default_lesson: str) -> list[tuple[str, str, str, str, str, str]]:
    """
    Returns tuples: lesson, word, transliteration, translation, example, conjugations.
    Formats (comma/tab separated):
      word
      word, translit
      word, translit, translation
      word, translit, translation, example
      lesson, word, translit, translation, example
      lesson, word, translit, translation, example, conjugations
    """
    rows: list[tuple[str, str, str, str, str, str]] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in re.split(r"[\t,;]", line) if p.strip()]
        lesson, word, translit, trans, ex, conj = (
            default_lesson,
            "",
            "",
            "",
            "",
            "",
        )
        if len(parts) == 1:
            word = parts[0]
        elif len(parts) == 2:
            word, translit = parts[0], parts[1]
        elif len(parts) == 3:
            word, translit, trans = parts[0], parts[1], parts[2]
        elif len(parts) == 4:
            word, translit, trans, ex = parts[0], parts[1], parts[2], parts[3]
        elif len(parts) == 5:
            lesson, word, translit, trans, ex = parts[0], parts[1], parts[2], parts[3], parts[4]
        elif len(parts) >= 6:
            lesson, word, translit, trans, ex, conj = (
                parts[0],
                parts[1],
                parts[2],
                parts[3],
                parts[4],
                parts[5],
            )
        else:
            continue
        if word:
            rows.append((lesson, word, translit, trans or "-", ex or "-", conj))
    return rows


def render_admin_panel() -> None:
    st.sidebar.markdown(f"## {bilingual_button_label('Teacher', 'מורה')}")
    admin_password = st.secrets.get("admin", {}).get("password")
    if not admin_password:
        st.sidebar.info("Set [admin].password in secrets.toml")
        return

    if st.sidebar.text_input(bilingual_button_label("Password", "סיסמה"), type="password") != admin_password:
        st.sidebar.caption("Enter password · הזן סיסמה")
        return

    st.sidebar.success("Unlocked · פתוח")

    df = st.session_state.get("sheet_df")
    if df is None or (hasattr(df, "empty") and df.empty):
        try:
            refresh_all_data(force=True)
            df = st.session_state.get("sheet_df")
        except Exception:
            pass

    student_names: list[str] = []
    if df is not None and COL_STUDENT in df.columns:
        student_names = sorted(
            {str(x).strip() for x in df[COL_STUDENT].dropna().astype(str) if str(x).strip()},
            key=str.casefold,
        )

    st.sidebar.markdown("---")
    if student_names:
        admin_student = st.sidebar.selectbox(
            bilingual_button_label("Student", "תלמיד"),
            options=student_names,
            key="admin_student_input",
        )
    else:
        admin_student = st.sidebar.text_input(
            bilingual_button_label("Student", "תלמיד"),
            key="admin_student_input",
        )
    st.sidebar.text_input(bilingual_button_label("Lesson", "שיעור"), value="1", key="admin_lesson_input")
    st.sidebar.text_input(bilingual_button_label("Word", "מילה"), key="admin_word_input")
    st.sidebar.text_input(bilingual_button_label("Transliteration", "תעתיק"), key="admin_translit_input")

    if st.sidebar.button(bilingual_button_label("AI translate + example", "תרגום AI"), key="admin_ai"):
        word_clean = (st.session_state.get("admin_word_input") or "").strip()
        student_clean = (st.session_state.get("admin_student_input") or "").strip()
        if not word_clean:
            st.sidebar.warning("Enter a word · הזן מילה")
        elif not student_clean:
            st.sidebar.warning("Select student · בחר תלמיד")
        elif word_exists_for_student(student_clean, word_clean):
            st.sidebar.warning("Word exists · המילה קיימת")
        else:
            try:
                trans, ex = generate_vocab_with_ai(word_clean)
                st.session_state["admin_translation"] = trans
                st.session_state["admin_usage_example"] = ex
                st.sidebar.success("Generated · נוצר")
            except ResourceExhausted as exc:
                wait_s = _extract_wait_seconds(format_error(exc)) or 60
                st.session_state["gemini_quota_until"] = time.time() + wait_s
                st_autorefresh(interval=1000, key="teacher_quota_tick")
            except Exception as exc:
                st.sidebar.error(format_error(exc))

    with st.sidebar.form("admin_save_word_form"):
        fs = st.text_input("Student", value=str(admin_student or ""), key="admin_student_save")
        fl = st.text_input("Lesson", value=st.session_state.get("admin_lesson_input", "1"), key="admin_lesson_save")
        fw = st.text_input("Word", value=st.session_state.get("admin_word_input", ""), key="admin_word_save")
        ftr = st.text_input("Transliteration", value=st.session_state.get("admin_translit_input", ""), key="admin_translit_save")
        ft = st.text_area("Translation", value=st.session_state.get("admin_translation", ""), height=70, key="admin_translation_save")
        fe = st.text_area("Usage example", value=st.session_state.get("admin_usage_example", ""), height=80, key="admin_example_save")
        fc = st.text_area(
            "Verb conjugations (Present: … | Past: … | Future: …)",
            height=60,
            key="admin_conj_save",
            placeholder="Present: … | Past: … | Future: …",
        )
        if st.form_submit_button(bilingual_button_label("Save word", "שמור"), use_container_width=True):
            if not all([fs.strip(), fl.strip(), fw.strip(), ft.strip(), fe.strip()]):
                st.sidebar.warning("Fill required fields · מלא שדות חובה")
            else:
                try:
                    append_word_row(
                        fs.strip(),
                        fl.strip(),
                        fw.strip(),
                        ft.strip(),
                        fe.strip(),
                        transliteration=ftr.strip(),
                        conjugations=fc.strip(),
                    )
                    refresh_all_data(force=True)
                    st.sidebar.success("Saved · נשמר")
                    st.rerun()
                except Exception as exc:
                    st.sidebar.error(format_error(exc))

    st.sidebar.markdown("---")
    st.sidebar.markdown(f"### {bilingual_button_label('Bulk upload', 'העלאה מרוכזת')}")
    st.sidebar.caption(
        "lesson,word,translit,translation,example,conjugations — or word only (uses lesson above)"
    )
    bulk_text = st.sidebar.text_area("Paste words", height=120, key="admin_bulk_text")
    if st.sidebar.button(bilingual_button_label("Upload", "העלה"), key="admin_bulk_upload"):
        student_clean = (st.session_state.get("admin_student_input") or "").strip()
        default_lesson = (st.session_state.get("admin_lesson_input") or "1").strip()
        if not student_clean:
            st.sidebar.warning("Select student")
        else:
            parsed = _parse_bulk_lines(bulk_text or "", default_lesson)
            if not parsed:
                st.sidebar.warning("No valid rows")
            else:
                sheet_rows = [
                    [student_clean, lesson, word, translit, trans, ex, conj]
                    for lesson, word, translit, trans, ex, conj in parsed
                ]
                try:
                    n = append_words_bulk(sheet_rows)
                    refresh_all_data(force=True)
                    st.sidebar.success(f"Added {n} words · נוספו {n}")
                    st.rerun()
                except Exception as exc:
                    st.sidebar.error(format_error(exc))
