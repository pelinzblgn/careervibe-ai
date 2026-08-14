from __future__ import annotations
import streamlit as st
from app.components.ui import hero
def render_about()->None:
    hero("Hakkında & Sistem Bilgisi","CareerVibe AI'nin analiz yaklaşımı, gizlilik ilkeleri ve teknik mimarisi.")
    a,b,c=st.columns(3); a.metric("Analiz Boyutu","4"); b.metric("CV Formatı","PDF / DOCX / TXT"); c.metric("Veri İşleme","Yerel")
    st.markdown("""### CareerVibe AI
CareerVibe AI, CV ile hedef iş ilanı arasındaki uyumu açıklanabilir NLP teknikleriyle analiz eden kariyer karar destek uygulamasıdır.

**Analiz motoru**
- Anlamsal uyum: TF-IDF + Cosine Similarity
- Beceri uyumu: teknik beceri sözlüğü ve alias eşleştirme
- ATS kapsaması: ilan anahtar kelimelerinin CV'deki görünürlüğü
- Kanıt skoru: proje, aksiyon ve ölçülebilir sonuç sinyalleri

**Gizlilik:** CV içeriği yerel işlenir ve harici bir LLM API'sine gönderilmez.

**Kullanım amacı:** Otomatik işe alım kararı vermek değil; adayın CV'sini hedef pozisyona göre geliştirmesine yardımcı olmaktır.
""")
