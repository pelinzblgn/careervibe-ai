from __future__ import annotations
import pandas as pd
import streamlit as st
from app.components.ui import hero
from src.services.analysis_service import analyze_match
from src.services.text_service import TextExtractionError, extract_text_from_bytes

def render_compare()->None:
    hero("Pozisyon Karşılaştırma","Tek bir CV'yi üç farklı iş ilanına karşı değerlendirin ve en güçlü eşleşmenizi görün.")
    st.markdown("### 1. CV")
    cv_file=st.file_uploader("CV yükleyin",type=["pdf","docx","txt"],key="compare_cv",label_visibility="collapsed")
    cv_text=None
    if cv_file is not None:
        try:
            cv_text=extract_text_from_bytes(cv_file.name,cv_file.getvalue())
            st.markdown(f'<div class="upload-status"><b>✓ {cv_file.name}</b> karşılaştırmaya hazır.</div>',unsafe_allow_html=True)
        except TextExtractionError as exc: st.error(str(exc))
    st.divider(); st.markdown("### 2. Karşılaştırılacak pozisyonlar")
    cols=st.columns(3,gap="medium"); jobs=[]
    for i,col in enumerate(cols,1):
        with col:
            st.markdown(f"#### Pozisyon {i}")
            title=st.text_input("Pozisyon adı",key=f"job_title_{i}",placeholder="Örn. AI Engineer")
            text=st.text_area("İş ilanı",height=260,key=f"job_text_{i}",placeholder="İlan metnini buraya yapıştırın...")
            jobs.append((title,text))
    valid=[(t.strip() or f"Pozisyon {i+1}",x) for i,(t,x) in enumerate(jobs) if len(x.strip())>=80]
    ready=bool(cv_text) and len(valid)>=2
    st.caption("Sağlıklı bir karşılaştırma için en az 2 iş ilanı ekleyin.")
    if st.button("📊 Pozisyonları Karşılaştır",type="primary",use_container_width=True,disabled=not ready):
        rows=[]; details={}
        for title,text in valid:
            r=analyze_match(cv_text,text); details[title]=r
            rows.append({"Pozisyon":title,"Genel Uyum":r.overall_score,"Beceri":r.skill_score,"ATS":r.keyword_score,"Kanıt":r.evidence_score,"Eşleşen":len(r.matched_skills),"Eksik":len(r.missing_skills)})
        df=pd.DataFrame(rows).sort_values("Genel Uyum",ascending=False).reset_index(drop=True)
        df.insert(0,"Sıra",[f"#{i}" for i in range(1,len(df)+1)])
        best=df.iloc[0]; st.divider(); st.success(f"🏆 En güçlü eşleşme: {best['Pozisyon']} — %{best['Genel Uyum']:.1f}")
        podium=st.columns(len(df)); medals=["🥇","🥈","🥉"]
        for i,(_,row) in enumerate(df.iterrows()):
            with podium[i]: st.metric(f"{medals[i]} {row['Pozisyon']}",f"%{row['Genel Uyum']:.1f}")
        st.dataframe(df,use_container_width=True,hide_index=True); st.bar_chart(df.set_index("Pozisyon")["Genel Uyum"])
        st.subheader("Pozisyon Bazlı Beceri Açıkları")
        for title in df["Pozisyon"]:
            r=details[title]
            with st.expander(f"{title} • %{r.overall_score:.1f}"):
                st.write("**Eşleşen:**",", ".join(r.matched_skills) or "Yok")
                st.write("**Eksik / görünmeyen:**",", ".join(r.missing_skills) or "Yok")
