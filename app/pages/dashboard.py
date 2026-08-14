from __future__ import annotations

import pandas as pd
import streamlit as st

from app.components.ui import hero
from src.repositories.analysis_repository import delete_all, list_analyses


def render_dashboard() -> None:
    hero(
        "Kariyer Analiz Dashboard'u",
        "Geçmiş analizlerinizi inceleyin, en güçlü pozisyonları ve skor gelişimini takip edin.",
    )

    rows = list_analyses(200)
    if not rows:
        st.info("Henüz kayıtlı analiz bulunmuyor.")
        return

    df = pd.DataFrame(rows)
    a, b, c, d = st.columns(4)
    a.metric("Toplam Analiz", len(df))
    b.metric("Ortalama Uyum", f"%{df['overall_score'].mean():.1f}")
    c.metric("En İyi Uyum", f"%{df['overall_score'].max():.1f}")
    d.metric("İncelenen Rol", df["job_title"].nunique())

    st.subheader("Uyum Skoru Geçmişi")
    chart_df = df.sort_values("id").set_index("created_at")[["overall_score"]]
    st.line_chart(chart_df)

    st.subheader("En Güçlü Pozisyonlar")
    top = (
        df.groupby("job_title", as_index=False)["overall_score"]
        .max()
        .sort_values("overall_score", ascending=False)
        .head(8)
    )
    st.bar_chart(top.set_index("job_title")["overall_score"])

    st.subheader("Kayıtlı Analizler")
    st.dataframe(df, use_container_width=True, hide_index=True)

    with st.expander("Tehlikeli alan"):
        st.warning("Bu işlem yerel analiz geçmişinin tamamını kalıcı olarak siler.")
        if st.button("Tüm geçmişi sil"):
            delete_all()
            st.success("Geçmiş silindi.")
            st.rerun()
