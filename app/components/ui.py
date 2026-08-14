from __future__ import annotations

import streamlit as st


def hero(title: str, subtitle: str) -> None:
    st.markdown(
        f"""
        <div class="cv-hero">
            <h1 style="margin:0">{title}</h1>
            <p class="cv-muted" style="margin:.5rem 0 0 0">{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def pills(items: tuple[str, ...] | list[str]) -> None:
    if not items:
        st.caption("None detected.")
        return
    html = "".join(f'<span class="cv-pill">{item}</span>' for item in items)
    st.markdown(html, unsafe_allow_html=True)
