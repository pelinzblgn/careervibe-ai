from __future__ import annotations
import streamlit as st
from app.pages.about import render_about
from app.pages.analyze import render_analyze
from app.pages.compare import render_compare
from app.pages.dashboard import render_dashboard
from app.pages.coach import render_coach
from src.core.config import settings
from src.core.database import init_database

def _open_workspace()->None:
    st.session_state.show_about=False


def run()->None:
    st.set_page_config(page_title=settings.app_name,page_icon="🎯",layout="wide",initial_sidebar_state="expanded")
    init_database(); _inject_css()
    if "workspace_page" not in st.session_state: st.session_state.workspace_page="Analiz Et"
    if "show_about" not in st.session_state: st.session_state.show_about=False
    with st.sidebar:
        st.markdown("""<div class="brand"><div class="brand-mark">CV</div><div><div class="brand-title">CareerVibe AI</div><div class="brand-sub">Career Intelligence Platform</div></div></div><div class="nav-label">ÇALIŞMA ALANI</div>""",unsafe_allow_html=True)
        page=st.radio("Menü",["Analiz Et","İşleri Karşılaştır","AI Kariyer Koçu","Dashboard"],key="workspace_page",label_visibility="collapsed",on_change=_open_workspace)
        st.markdown("""<div class="privacy-card"><div class="privacy-title">🔒 Yerel veri işleme</div><div class="privacy-text">CV içeriğiniz harici bir LLM servisine gönderilmez.</div></div>""",unsafe_allow_html=True)
        st.divider()
        if st.button("ⓘ  Hakkında & Sistem Bilgisi",use_container_width=True): st.session_state.show_about=True
        st.caption(f"CareerVibe AI • v{settings.version}")
    if st.session_state.show_about: render_about()
    elif page=="Analiz Et": render_analyze()
    elif page=="İşleri Karşılaştır": render_compare()
    elif page=="AI Kariyer Koçu": render_coach()
    else: render_dashboard()

def _inject_css()->None:
    st.markdown("""
    <style>
    .block-container{padding-top:1.35rem;padding-bottom:3rem;max-width:1280px}
    .brand{display:flex;align-items:center;gap:.75rem;padding:.25rem 0 1.15rem}
    .brand-mark{width:42px;height:42px;border-radius:12px;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:.88rem;background:linear-gradient(135deg,#ff4b4b,#7c4dff);color:white}
    .brand-title{font-size:1.15rem;font-weight:800}.brand-sub{font-size:.72rem;opacity:.58}
    .nav-label{font-size:.68rem;font-weight:750;letter-spacing:.12em;opacity:.46;margin:.2rem 0 .55rem}
    .privacy-card{border:1px solid rgba(255,255,255,.08);border-radius:15px;padding:.9rem;background:rgba(255,255,255,.025);margin-top:1.25rem}
    .privacy-title{font-weight:700;font-size:.86rem;margin-bottom:.35rem}.privacy-text{font-size:.77rem;opacity:.66;line-height:1.5}
    .cv-hero{border:1px solid rgba(255,255,255,.10);border-radius:24px;padding:1.65rem 1.8rem;margin-bottom:1.25rem;background:radial-gradient(circle at 88% 15%,rgba(124,77,255,.13),transparent 30%),linear-gradient(135deg,rgba(255,75,75,.08),rgba(255,255,255,.018));box-shadow:0 16px 42px rgba(0,0,0,.14)}
    .cv-hero h1{font-size:2.2rem;letter-spacing:-.035em}.cv-muted{opacity:.68;max-width:850px;line-height:1.6}
    .cv-pill{display:inline-block;padding:.34rem .68rem;border-radius:999px;border:1px solid rgba(255,255,255,.13);margin:.16rem .18rem .16rem 0;font-size:.84rem;background:rgba(255,255,255,.035)}
    .upload-status{border:1px solid rgba(80,200,120,.28);border-radius:14px;padding:.8rem 1rem;background:rgba(80,200,120,.055);margin:.45rem 0 .8rem}
    .micro-copy{font-size:.78rem;opacity:.58;line-height:1.5}
    div[data-testid="stMetric"]{background:rgba(255,255,255,.025);border:1px solid rgba(255,255,255,.08);padding:14px 16px;border-radius:16px}
    .stButton>button,.stDownloadButton>button{border-radius:12px;font-weight:650}
    div[data-testid="stFileUploaderDropzone"]{border-radius:16px;min-height:130px}
    </style>""",unsafe_allow_html=True)
