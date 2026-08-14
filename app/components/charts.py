from __future__ import annotations

import plotly.graph_objects as go


def score_gauge(score: float, title: str):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        number={"suffix": "%", "font": {"size": 42}},
        title={"text": title},
        gauge={
            "axis": {"range": [0, 100]},
            "bar": {"thickness": 0.28},
            "steps": [
                {"range": [0, 50]},
                {"range": [50, 75]},
                {"range": [75, 100]},
            ],
            "threshold": {
                "line": {"width": 3},
                "thickness": 0.75,
                "value": 70,
            },
        },
    ))
    fig.update_layout(height=270, margin=dict(l=25, r=25, t=55, b=10))
    return fig


def score_breakdown(result):
    labels = ["Anlamsal", "Beceri", "ATS", "Kanıt"]
    values = [
        result.semantic_score,
        result.skill_score,
        result.keyword_score,
        result.evidence_score,
    ]
    fig = go.Figure(data=[go.Bar(
        x=labels, y=values,
        text=[f"%{v:.1f}" for v in values],
        textposition="auto",
    )])
    fig.update_yaxes(range=[0, 100], title="Skor")
    fig.update_layout(height=315, margin=dict(l=20, r=20, t=20, b=20))
    return fig


def radar_chart(result):
    categories = ["Anlamsal", "Beceri", "ATS", "Kanıt"]
    values = [
        result.semantic_score,
        result.skill_score,
        result.keyword_score,
        result.evidence_score,
    ]
    values += values[:1]
    categories += categories[:1]
    fig = go.Figure(data=go.Scatterpolar(
        r=values,
        theta=categories,
        fill="toself",
        name="Profil",
    ))
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        showlegend=False,
        height=340,
        margin=dict(l=30, r=30, t=30, b=30),
    )
    return fig
