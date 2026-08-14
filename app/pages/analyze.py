from __future__ import annotations
import pandas as pd
import streamlit as st
from app.components.charts import radar_chart, score_breakdown, score_gauge
from app.components.ui import hero, pills
from src.repositories.analysis_repository import save_analysis
from src.services.analysis_service import analyze_match
from src.services.report_service import build_html_report, build_text_report
from src.services.text_service import TextExtractionError, extract_text_from_bytes

def _show_profile(profile)->None:
    st.subheader("CV Intelligence")
    st.caption("CV'nizden otomatik ayrıştırılan profesyonel profil.")
    tabs=st.tabs(["Beceriler","Deneyim","Projeler","Eğitim","Sertifikalar"])
    with tabs[0]: pills(profile.skills)
    for tab,values in zip(tabs[1:],[profile.experience,profile.projects,profile.education,profile.certifications]):
        with tab:
            if values:
                for item in values: st.write("•",item)
            else: st.caption("Bu bölüm CV formatından otomatik ayrıştırılamadı.")

def render_analyze()->None:
    hero("CV ↔ İş Eşleşmesi","CV'nizi yükleyin ve hedef iş ilanını ekleyin. CareerVibe; beceri, ATS, anlamsal uyum ve deneyim kanıtlarını tek analizde birleştirir.")
    left,right=st.columns([.9,1.1],gap="large"); cv_text=None
    with left:
        st.markdown("### CV'nizi yükleyin"); st.caption("PDF veya DOCX önerilir • Maksimum 5 MB")
        cv_file=st.file_uploader("CV dosyası",type=["pdf","docx","txt"],key="analyze_cv",label_visibility="collapsed")
        if cv_file is not None:
            try:
                cv_text=extract_text_from_bytes(cv_file.name,cv_file.getvalue())
                st.markdown(f'<div class="upload-status"><b>✓ CV başarıyla okundu</b><br><span class="micro-copy">{cv_file.name} • {len(cv_text):,} karakter analiz için hazır</span></div>',unsafe_allow_html=True)
                with st.expander("CV önizlemesi"): st.text(cv_text[:5000])
            except TextExtractionError as exc: st.error(str(exc))
        st.markdown('<div class="micro-copy">CV metnini elle kopyalamanıza gerek yok. Dosya otomatik okunur.</div>',unsafe_allow_html=True)
    with right:
        st.markdown("### Hedef pozisyon")
        a,b=st.columns(2)
        with a: job_title=st.text_input("İş unvanı",placeholder="Junior AI Engineer")
        with b: company=st.text_input("Şirket",placeholder="Opsiyonel")
        job_text=st.text_area("İş ilanı",height=270,placeholder="Sorumluluklar ve aranan nitelikler...")
    ready=bool(cv_text) and len(job_text.strip())>=80
    st.caption("Analiz için bir CV dosyası ve kapsamlı bir iş ilanı gereklidir.")
    if st.button("🚀 Profesyonel Analizi Çalıştır",type="primary",use_container_width=True,disabled=not ready):
        title=job_title.strip() or "İsimsiz Pozisyon"
        with st.spinner("Beceri uyumu, ATS kapsaması ve deneyim kanıtları analiz ediliyor..."): result=analyze_match(cv_text,job_text)
        save_analysis(result,cv_file.name,title,company.strip())
        st.session_state["latest_result"]=result
        st.session_state["latest_meta"]={"cv_name":cv_file.name,"job_title":title,"company":company.strip()}

    result = st.session_state.get("latest_result")
    meta = st.session_state.get("latest_meta")
    if result is None:
        st.info("Analiz sonucunuz burada görüntülenecek.")
        return

    st.success("Analiz tamamlandı ve yerel veritabanına kaydedildi.")

    coach_col, _ = st.columns([1, 2])
    if coach_col.button("💬 Bu Analizi AI Koçla Konuş", type="primary", use_container_width=True):
        st.session_state.workspace_page = "AI Kariyer Koçu"
        st.session_state.show_about = False
        st.rerun()

    a, b, c, d, e = st.columns(5)
    a.metric("Genel Uyum", f"%{result.overall_score:.1f}")
    b.metric("Anlamsal", f"%{result.semantic_score:.1f}")
    c.metric("Beceri", f"%{result.skill_score:.1f}")
    d.metric("ATS", f"%{result.keyword_score:.1f}")
    e.metric("Kanıt", f"%{result.evidence_score:.1f}")

    x, y, z = st.columns([1, 1.15, 1.15], gap="large")
    with x:
        st.plotly_chart(score_gauge(result.overall_score, "Genel Uyum"), use_container_width=True)
    with y:
        st.plotly_chart(score_breakdown(result), use_container_width=True)
    with z:
        st.plotly_chart(radar_chart(result), use_container_width=True)

    st.markdown("### Karar Özeti")
    st.info(result.verdict)
    st.write(result.summary)

    s1, s2 = st.columns(2, gap="large")
    with s1:
        st.markdown("#### 💪 Güçlü Yönler")
        for item in result.strengths:
            st.write("•", item)
    with s2:
        st.markdown("#### ⚠️ Riskler")
        for item in result.risks:
            st.write("•", item)

    st.divider()
    m1, m2 = st.columns(2, gap="large")
    with m1:
        st.markdown("### ✅ Eşleşen Beceriler")
        pills(result.matched_skills)
    with m2:
        st.markdown("### ⚠️ Eksik / CV'de Görünmeyen")
        pills(result.missing_skills)

    st.divider()
    _show_profile(result.cv_profile)

    st.divider()
    st.subheader("Akıllı Kariyer Koçu")
    st.caption("Analiz sonuçlarından üretilen, uygulanabilir başvuru öncesi adımlar.")
    for i, action in enumerate(result.coach_actions, 1):
        st.markdown(f"**{i}.** {action}")

    st.divider()
    st.subheader("Öncelikli Aksiyon Planı")
    for idx, rec in enumerate(result.recommendations, 1):
        icon = {"high": "🔴", "medium": "🟠", "low": "🟢"}.get(rec.priority, "•")
        with st.expander(f"{icon} {idx}. {rec.title}", expanded=idx == 1):
            st.write(rec.detail)

    st.divider()
    st.subheader("ATS Anahtar Kelime Kontrolü")
    kw_df = pd.DataFrame(result.keyword_rows)
    if not kw_df.empty:
        st.dataframe(
            kw_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "keyword": "Anahtar Kelime",
                "in_cv": st.column_config.CheckboxColumn("CV'de Var"),
            },
        )

    txt = build_text_report(result, **meta)
    html = build_html_report(result, **meta)
    dl1, dl2 = st.columns(2)
    dl1.download_button(
        "⬇️ TXT Raporunu İndir",
        data=txt.encode("utf-8"),
        file_name="careervibe_analiz_raporu.txt",
        mime="text/plain",
        use_container_width=True,
    )
    dl2.download_button(
        "⬇️ HTML Raporunu İndir",
        data=html.encode("utf-8"),
        file_name="careervibe_analiz_raporu.html",
        mime="text/html",
        use_container_width=True,
    )
