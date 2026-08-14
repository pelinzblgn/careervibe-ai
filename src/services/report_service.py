from __future__ import annotations

from html import escape
from src.domain.models import AnalysisResult


def build_text_report(result: AnalysisResult, cv_name: str, job_title: str, company: str = "") -> str:
    lines = [
        "CAREERVIBE AI — CV / İŞ UYUM RAPORU",
        "=" * 55,
        f"CV: {cv_name}",
        f"Pozisyon: {job_title}",
        f"Şirket: {company or '-'}",
        "",
        f"Genel Uyum: %{result.overall_score:.1f}",
        f"Anlamsal Benzerlik: %{result.semantic_score:.1f}",
        f"Beceri Uyumu: %{result.skill_score:.1f}",
        f"ATS Kapsaması: %{result.keyword_score:.1f}",
        f"Deneyim Kanıtı: %{result.evidence_score:.1f}",
        "",
        "KARAR",
        result.verdict,
        "",
        "GÜÇLÜ YÖNLER",
        *[f"- {x}" for x in result.strengths],
        "",
        "RİSKLER",
        *[f"- {x}" for x in result.risks],
        "",
        "EŞLEŞEN BECERİLER",
        ", ".join(result.matched_skills) or "Yok",
        "",
        "EKSİK / CV'DE GÖRÜNMEYEN",
        ", ".join(result.missing_skills) or "Yok",
        "",
        "KARİYER KOÇU",
        *[f"{i}. {x}" for i, x in enumerate(result.coach_actions, 1)],
        "",
        "AKSİYON PLANI",
    ]
    for i, rec in enumerate(result.recommendations, 1):
        lines.append(f"{i}. [{rec.priority.upper()}] {rec.title}: {rec.detail}")
    lines += [
        "",
        "NOT",
        "CareerVibe AI eğitim ve kariyer desteği amaçlıdır; otomatik işe alım kararı vermez.",
    ]
    return "\n".join(lines)


def build_html_report(result: AnalysisResult, cv_name: str, job_title: str, company: str = "") -> str:
    def lis(items):
        return "".join(f"<li>{escape(x)}</li>" for x in items) or "<li>Yok</li>"

    recs = "".join(
        f"<li><strong>{escape(r.title)}</strong> — {escape(r.detail)}</li>"
        for r in result.recommendations
    )
    metrics = [
        ("Genel", result.overall_score),
        ("Anlamsal", result.semantic_score),
        ("Beceri", result.skill_score),
        ("ATS", result.keyword_score),
        ("Kanıt", result.evidence_score),
    ]
    metric_html = "".join(
        f'<div class="metric"><b>%{v:.1f}</b><br><small>{escape(k)}</small></div>'
        for k, v in metrics
    )

    return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>CareerVibe AI Raporu</title>
<style>
body{{font-family:Arial,sans-serif;max-width:960px;margin:40px auto;line-height:1.55;color:#20242b}}
.card{{border:1px solid #ddd;border-radius:14px;padding:18px;margin:14px 0}}
.grid{{display:grid;grid-template-columns:repeat(5,1fr);gap:12px}}
.metric{{border:1px solid #ddd;border-radius:12px;padding:14px}}
small{{color:#666}}
</style></head><body>
<h1>CareerVibe AI</h1>
<p><strong>CV:</strong> {escape(cv_name)}<br>
<strong>Pozisyon:</strong> {escape(job_title)}<br>
<strong>Şirket:</strong> {escape(company or "-")}</p>
<div class="grid">{metric_html}</div>
<div class="card"><h2>Karar</h2><p>{escape(result.verdict)}</p><p>{escape(result.summary)}</p></div>
<div class="card"><h2>Güçlü Yönler</h2><ul>{lis(result.strengths)}</ul></div>
<div class="card"><h2>Riskler</h2><ul>{lis(result.risks)}</ul></div>
<div class="card"><h2>Eşleşen Beceriler</h2><ul>{lis(result.matched_skills)}</ul></div>
<div class="card"><h2>Eksik / Görünmeyen</h2><ul>{lis(result.missing_skills)}</ul></div>
<div class="card"><h2>Kariyer Koçu</h2><ol>{lis(result.coach_actions)}</ol></div>
<div class="card"><h2>Aksiyon Planı</h2><ol>{recs}</ol></div>
<p><small>Eğitim ve kariyer desteği amaçlıdır. Otomatik işe alım kararı değildir.</small></p>
</body></html>"""
