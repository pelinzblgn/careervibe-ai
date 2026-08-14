from __future__ import annotations

import streamlit as st

from app.components.ui import hero, pills
from src.services.coach_service import CoachContext, answer_question, suggested_questions


def _context_from_session() -> CoachContext | None:
    result = st.session_state.get("latest_result")
    meta = st.session_state.get("latest_meta") or {}
    if result is None:
        return None
    return CoachContext(
        job_title=meta.get("job_title", "Hedef Pozisyon"),
        company=meta.get("company", ""),
        cv_name=meta.get("cv_name", "CV"),
        result=result,
    )


def render_coach() -> None:
    hero(
        "AI Kariyer Koçu",
        "Son CV analizinizin sonuçlarını bilen, bağlama duyarlı kariyer asistanı. Başvuru, CV, beceri açığı ve mülakat hazırlığı hakkında konuşun.",
    )
    context = _context_from_session()
    if context is None:
        st.info("Koçu kullanmak için önce **Analiz Et** bölümünde bir CV ve iş ilanı analizi çalıştırın.")
        if st.button("Analiz Et'e Git", type="primary"):
            st.session_state.workspace_page = "Analiz Et"
            st.session_state.show_about = False
            st.rerun()
        return

    r = context.result
    st.markdown(f"### {context.job_title}" + (f" · {context.company}" if context.company else ""))
    a, b, c = st.columns(3)
    a.metric("Genel Uyum", f"%{r.overall_score:.1f}")
    b.metric("Beceri Uyumu", f"%{r.skill_score:.1f}")
    c.metric("ATS", f"%{r.keyword_score:.1f}")

    with st.expander("Koçun kullandığı analiz bağlamı"):
        st.markdown("**Eşleşen beceriler**")
        pills(r.matched_skills)
        st.markdown("**Eksik / görünmeyen beceriler**")
        pills(r.missing_skills)

    st.markdown("### Hızlı Sorular")
    suggestions = suggested_questions(context)
    cols = st.columns(2)
    clicked = None
    for i, prompt in enumerate(suggestions):
        if cols[i % 2].button(prompt, key=f"coach_suggestion_{i}", use_container_width=True):
            clicked = prompt

    if "coach_messages" not in st.session_state:
        st.session_state.coach_messages = []
    if st.session_state.get("coach_context_role") != context.job_title:
        st.session_state.coach_messages = []
        st.session_state.coach_context_role = context.job_title

    for message in st.session_state.coach_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    typed = st.chat_input("CareerVibe Coach'a sorun...")
    prompt = clicked or typed
    if prompt:
        st.session_state.coach_messages.append({"role": "user", "content": prompt})
        answer = answer_question(prompt, context)
        st.session_state.coach_messages.append({"role": "assistant", "content": answer})
        st.rerun()

    if st.session_state.coach_messages:
        if st.button("Sohbeti temizle"):
            st.session_state.coach_messages = []
            st.rerun()

    st.caption("CareerVibe Coach karar destek amaçlıdır. Yanıtlar son analizinizdeki açıklanabilir sinyallerden üretilir; işe alım kararı vermez.")
