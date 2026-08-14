from __future__ import annotations

import re
from dataclasses import dataclass

from src.domain.models import AnalysisResult


@dataclass(frozen=True)
class CoachContext:
    job_title: str
    company: str
    cv_name: str
    result: AnalysisResult


def suggested_questions(context: CoachContext) -> tuple[str, ...]:
    return (
        "Bu ilana başvurmalı mıyım?",
        "CV'mdeki en kritik 3 eksik nedir?",
        "Mülakata nasıl hazırlanmalıyım?",
        "CV'mi bu role göre nasıl güçlendirebilirim?",
    )


def _top(items: tuple[str, ...], n: int = 5) -> str:
    return ", ".join(items[:n]) if items else "belirgin bir madde yok"


def answer_question(question: str, context: CoachContext) -> str:
    q = re.sub(r"\s+", " ", question.lower()).strip()
    r = context.result
    role = context.job_title or "hedef pozisyon"

    if any(k in q for k in ("başvur", "uygun muy", "şans", "değer mi")):
        if r.overall_score >= 68:
            decision = "Başvuru mantıklı görünüyor."
        elif r.overall_score >= 52:
            decision = "Başvurabilirsiniz; ancak önce CV'yi ilana özel güçlendirmek faydalı olur."
        else:
            decision = "Şu an eşleşme zayıf; başvurmadan önce kritik beceri açıklarını kapatmak daha etkili olabilir."
        return (
            f"{decision} {role} için genel uyumunuz %{r.overall_score:.1f}. "
            f"Beceri uyumu %{r.skill_score:.1f}, ATS kapsaması %{r.keyword_score:.1f}. "
            f"En güçlü eşleşmeler: {_top(r.matched_skills)}. "
            f"Öncelikle görünür hale getirmeniz gereken alanlar: {_top(r.missing_skills, 3)}."
        )

    if any(k in q for k in ("eksik", "zayıf", "açık", "geliştir")):
        if r.missing_skills:
            return (
                f"{role} için en kritik görünen beceri açıkları: {_top(r.missing_skills, 5)}. "
                "Bunlardan gerçekten bildiklerinizi yalnız Skills bölümüne eklemek yerine bir proje veya deneyim maddesinde kanıtlayın. "
                "Bilmediklerinizi CV'ye eklemeyin; öğrenme planına alın."
            )
        return "İlanda algılanan teknik beceriler CV'nizde büyük ölçüde mevcut. Şimdi odağı ölçülebilir sonuçlara ve deneyim kanıtlarına vermek daha değerli."

    if any(k in q for k in ("mülakat", "interview", "soru")):
        focus = tuple(dict.fromkeys((*r.matched_skills[:4], *r.missing_skills[:3])))
        return (
            f"{role} mülakatı için önce şu alanları tekrar edin: {_top(focus, 7)}. "
            "Her güçlü beceri için STAR formatında kısa bir proje örneği hazırlayın: problem, yaptığınız teknik seçim, sizin katkınız ve ölçülebilir sonuç. "
            "CV'nizde yazan her teknoloji için 'neden kullandınız, alternatif neydi, sonuç ne oldu?' sorularına cevap verebilmelisiniz."
        )

    if any(k in q for k in ("cv", "ats", "özgeçmiş")):
        rec = r.recommendations[0].detail if r.recommendations else "İlana özel anahtar kelimeleri gerçek deneyiminizle ilişkilendirin."
        return (
            f"CV'nizi {role} için güçlendirirken ilk öncelik: {rec} "
            f"Şu an ATS kapsaması %{r.keyword_score:.1f}, kanıt skoru %{r.evidence_score:.1f}. "
            "En alakalı 2–3 projeyi üst sıralara taşıyın ve maddeleri 'eylem + teknoloji + çıktı' biçiminde yazın."
        )

    if any(k in q for k in ("güçlü", "iyi", "avantaj")):
        return (
            f"Bu rol için öne çıkan taraflarınız: {' '.join(r.strengths)} "
            f"Doğrudan eşleşen beceriler: {_top(r.matched_skills, 7)}. "
            "Bunları CV özetinde ve en ilgili proje/deneyim maddelerinde görünür tutun."
        )

    if any(k in q for k in ("plan", "30 gün", "öğren")):
        gaps = list(r.missing_skills[:3])
        gap_text = ", ".join(gaps) if gaps else "rolün ileri seviye teknik konuları"
        return (
            f"4 haftalık odak önerisi: 1. hafta {gap_text} için temel tekrar; 2. hafta küçük bir uygulama; "
            "3. hafta projeyi ölçülebilir çıktılarla tamamlayıp GitHub/portföy dokümantasyonu; 4. hafta CV güncelleme ve mülakat provası. "
            "Öğrenmediğiniz bir beceriyi CV'de varmış gibi göstermeyin."
        )

    return (
        f"Son {role} analiziniz üzerinden yardımcı olabilirim. Genel uyum %{r.overall_score:.1f}; "
        f"eşleşen beceriler: {_top(r.matched_skills)}; eksik/görünmeyen beceriler: {_top(r.missing_skills)}. "
        "Bana başvuru kararı, CV iyileştirme, beceri açıkları, mülakat hazırlığı veya çalışma planı hakkında soru sorabilirsiniz."
    )
