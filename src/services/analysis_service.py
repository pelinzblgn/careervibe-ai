from __future__ import annotations

import re
from collections import Counter

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.domain.models import AnalysisResult, CVProfile, Recommendation
from src.services.skills_catalog import SKILLS, SKILL_ALIASES


TR_STOPWORDS = {
    "ve", "veya", "ile", "için", "bir", "bu", "şu", "çok", "daha", "en", "olan",
    "olarak", "gibi", "göre", "ilgili", "üzerinde", "üzere", "tercihen", "aranan",
    "nitelikler", "sorumluluklar", "aday", "adaylar", "ekip", "iş", "pozisyon",
    "deneyim", "deneyimli", "bilgi", "sahip", "olmak", "edilecek", "çalışacak",
    "we", "our", "you", "your", "role", "team", "job", "candidate", "experience",
}
STOPWORDS = set(ENGLISH_STOP_WORDS) | TR_STOPWORDS

SECTION_PATTERNS = {
    "education": ("education", "eğitim", "öğrenim", "academic"),
    "experience": ("experience", "deneyim", "work experience", "iş deneyimi"),
    "projects": ("projects", "projeler", "project"),
    "certifications": ("certifications", "certificates", "sertifikalar", "sertifika"),
    "skills": ("skills", "technical skills", "beceriler", "teknik beceriler"),
}

EVIDENCE_WORDS = (
    "developed", "implemented", "designed", "built", "created", "optimized",
    "geliştirdim", "uyguladım", "tasarladım", "oluşturdum", "entegre", "implemented",
    "improved", "reduced", "increased", "achieved", "%", "ms", "users", "kullanıcı",
)


def normalize_text(text: str) -> str:
    text = text.lower()
    text = (
        text.replace("c++", "cplusplus")
        .replace("c#", "csharp")
        .replace(".net", "dotnet")
    )
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)
    text = re.sub(r"[^\wçğıöşü+\-#.%]", " ", text, flags=re.UNICODE)
    return re.sub(r"\s+", " ", text).strip()


def _contains_phrase(text: str, phrase: str) -> bool:
    phrase = normalize_text(phrase)
    return re.search(rf"(?<!\w){re.escape(phrase)}(?!\w)", text) is not None


def detect_skills(text: str) -> tuple[str, ...]:
    normalized = normalize_text(text)
    found = set()
    for skill in SKILLS:
        aliases = {skill, *SKILL_ALIASES.get(skill, [])}
        if any(_contains_phrase(normalized, alias) for alias in aliases):
            found.add(skill)
    return tuple(sorted(found, key=str.lower))


def semantic_similarity(cv_text: str, job_text: str) -> float:
    docs = [normalize_text(cv_text), normalize_text(job_text)]
    try:
        matrix = TfidfVectorizer(
            ngram_range=(1, 2),
            min_df=1,
            sublinear_tf=True,
            stop_words=list(STOPWORDS),
        ).fit_transform(docs)
        return float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0] * 100)
    except ValueError:
        return 0.0


def extract_keywords(text: str, top_n: int = 20) -> tuple[str, ...]:
    normalized = normalize_text(text)
    tokens = re.findall(r"\b[\wçğıöşü]{3,}\b", normalized, flags=re.UNICODE)
    filtered = [t for t in tokens if t not in STOPWORDS and not t.isdigit()]
    return tuple(word for word, _ in Counter(filtered).most_common(top_n))


def _skill_score(cv_skills: tuple[str, ...], job_skills: tuple[str, ...]) -> float:
    if not job_skills:
        return 50.0
    return len(set(cv_skills) & set(job_skills)) / len(set(job_skills)) * 100


def _evidence_score(cv_text: str, matched_skills: tuple[str, ...]) -> float:
    norm = normalize_text(cv_text)
    if not matched_skills:
        return 25.0
    evidence_hits = sum(1 for word in EVIDENCE_WORDS if word in norm)
    numeric_hits = len(re.findall(r"\b\d+(?:[.,]\d+)?%?\b", cv_text))
    base = min(100, 35 + evidence_hits * 6 + min(numeric_hits, 8) * 4)
    if len(matched_skills) >= 5:
        base += 8
    return float(min(100, base))


def _verdict(score: float) -> str:
    if score >= 82:
        return "Çok güçlü eşleşme — CV bu pozisyonla yüksek düzeyde örtüşüyor."
    if score >= 68:
        return "Güçlü eşleşme — birkaç hedefli düzenlemeyle başvuru daha rekabetçi olabilir."
    if score >= 52:
        return "Orta düzey eşleşme — başvuru öncesi CV'nin ilana özel uyarlanması önerilir."
    return "Düşük eşleşme — beceri ve içerik uyumu belirgin şekilde güçlendirilmeli."


def _extract_cv_profile(cv_text: str) -> CVProfile:
    lines = [x.strip(" •-\t") for x in cv_text.splitlines() if x.strip()]
    buckets = {k: [] for k in SECTION_PATTERNS}
    current = None

    for line in lines:
        low = line.lower().strip(": ")
        detected = None
        for section, aliases in SECTION_PATTERNS.items():
            if any(low == a or low.startswith(a + ":") for a in aliases):
                detected = section
                break
        if detected:
            current = detected
            continue
        if current and len(line) <= 220:
            buckets[current].append(line)

    skills = detect_skills(cv_text)
    return CVProfile(
        education=tuple(buckets["education"][:6]),
        experience=tuple(buckets["experience"][:8]),
        projects=tuple(buckets["projects"][:8]),
        certifications=tuple(buckets["certifications"][:6]),
        skills=skills,
    )


def _recommendations(
    missing: tuple[str, ...],
    keyword_rows: tuple[dict, ...],
    semantic: float,
    skill_score: float,
    evidence_score: float,
) -> tuple[Recommendation, ...]:
    recs: list[Recommendation] = []

    if missing:
        recs.append(Recommendation(
            "Eksik becerileri hedefleyin",
            "İlanda geçen ancak CV'de açıkça görünmeyen beceriler: "
            + ", ".join(missing[:8])
            + ". Gerçek deneyiminiz varsa bunları proje veya deneyim maddelerinde kanıtlayın.",
            "high",
        ))

    absent = [r["keyword"] for r in keyword_rows if not r["in_cv"]]
    if absent:
        recs.append(Recommendation(
            "ATS kelime kapsamasını güçlendirin",
            "İlanın önemli kelimelerinden bazıları CV'de görünmüyor: "
            + ", ".join(absent[:8])
            + ". Yalnızca gerçekten sahip olduğunuz deneyimleri ilan terminolojisiyle ifade edin.",
            "high" if len(absent) >= 8 else "medium",
        ))

    if evidence_score < 65:
        recs.append(Recommendation(
            "Becerileri ölçülebilir kanıta dönüştürün",
            "Proje ve deneyim maddelerinde 'eylem + teknoloji + çıktı' yapısını kullanın. "
            "Mümkünse süre, oran, kullanıcı sayısı, doğruluk veya performans sonucu ekleyin.",
            "high",
        ))

    if semantic < 55:
        recs.append(Recommendation(
            "Deneyim maddelerini hedef role göre yeniden çerçeveleyin",
            "CV ile ilan arasındaki anlatı benzerliği düşük. İlanın sorumluluk dilini, "
            "gerçek deneyiminizi bozmadan proje ve deneyim maddelerine yansıtın.",
            "medium",
        ))

    if skill_score >= 75 and semantic < 70:
        recs.append(Recommendation(
            "Skills bölümündeki teknolojileri deneyim içinde görünür yapın",
            "Teknik beceri eşleşmeniz yüksek ancak bağlam zayıf. Araç isimlerini yalnızca "
            "Skills bölümünde değil, gerçekleştirdiğiniz işlerin içinde de gösterin.",
            "medium",
        ))

    if not recs:
        recs.append(Recommendation(
            "Son kalite kontrolünü yapın",
            "Uyum güçlü. Her iddianın kısa, doğrulanabilir ve somut bir proje veya sonuçla "
            "desteklendiğini kontrol edin.",
            "low",
        ))

    return tuple(recs[:5])


def _strengths(matched: tuple[str, ...], semantic: float, evidence: float) -> tuple[str, ...]:
    items = []
    if matched:
        items.append(f"{len(matched)} teknik beceri ilanla doğrudan eşleşiyor.")
    if semantic >= 65:
        items.append("CV anlatısı ilan metniyle güçlü bağ kuruyor.")
    if evidence >= 70:
        items.append("CV'de becerileri destekleyen uygulama/çıktı sinyalleri güçlü.")
    if not items:
        items.append("CV'de geliştirilebilir ancak kullanılabilir bir teknik temel bulunuyor.")
    return tuple(items)


def _risks(missing: tuple[str, ...], keyword_score: float, evidence: float) -> tuple[str, ...]:
    items = []
    if len(missing) >= 4:
        items.append("İlanın birden fazla teknik beklentisi CV'de görünmüyor.")
    if keyword_score < 55:
        items.append("ATS anahtar kelime kapsaması düşük.")
    if evidence < 60:
        items.append("Beceriler yeterince ölçülebilir sonuçlarla kanıtlanmıyor.")
    if not items:
        items.append("Belirgin bir kritik risk tespit edilmedi.")
    return tuple(items)


def _coach_actions(missing: tuple[str, ...], matched: tuple[str, ...]) -> tuple[str, ...]:
    actions = [
        "CV başlığını ve özet bölümünü hedef pozisyonun adıyla uyumlu hale getirin.",
        "En alakalı 2–3 projeyi üst sıralara taşıyın ve her projede kullanılan teknolojileri belirtin.",
        "Her güçlü teknik beceri için en az bir proje/deneyim kanıtı gösterin.",
    ]
    if missing:
        actions.append("Eksik görünen becerilerden gerçekten bildiklerinizi CV'de görünür hale getirin: " + ", ".join(missing[:5]) + ".")
    if matched:
        actions.append("İlanda da geçen güçlü becerileri özet bölümünde doğal biçimde öne çıkarın: " + ", ".join(matched[:5]) + ".")
    return tuple(actions[:5])


def analyze_match(cv_text: str, job_text: str) -> AnalysisResult:
    cv_skills = detect_skills(cv_text)
    job_skills = detect_skills(job_text)
    matched = tuple(sorted(set(cv_skills) & set(job_skills), key=str.lower))
    missing = tuple(sorted(set(job_skills) - set(cv_skills), key=str.lower))

    semantic = semantic_similarity(cv_text, job_text)
    skill_score = _skill_score(cv_skills, job_skills)

    keywords = extract_keywords(job_text)
    cv_norm = normalize_text(cv_text)
    keyword_rows = tuple(
        {"keyword": kw, "in_cv": _contains_phrase(cv_norm, kw)}
        for kw in keywords
    )
    keyword_score = (
        sum(row["in_cv"] for row in keyword_rows) / len(keyword_rows) * 100
        if keyword_rows else 50.0
    )
    evidence = _evidence_score(cv_text, matched)

    overall = 0.34 * semantic + 0.36 * skill_score + 0.15 * keyword_score + 0.15 * evidence
    overall = max(0.0, min(100.0, overall))

    profile = _extract_cv_profile(cv_text)

    return AnalysisResult(
        overall_score=round(overall, 1),
        semantic_score=round(semantic, 1),
        skill_score=round(skill_score, 1),
        keyword_score=round(keyword_score, 1),
        evidence_score=round(evidence, 1),
        cv_skills=cv_skills,
        job_skills=job_skills,
        matched_skills=matched,
        missing_skills=missing,
        keyword_rows=keyword_rows,
        recommendations=_recommendations(missing, keyword_rows, semantic, skill_score, evidence),
        verdict=_verdict(overall),
        summary=(
            f"İlanda {len(job_skills)} tanımlı teknik beceri algılandı; "
            f"{len(matched)} tanesi CV ile eşleşiyor. ATS kelime kapsaması "
            f"%{keyword_score:.1f}, deneyim kanıt skoru %{evidence:.1f}. "
            "Genel skor dört açıklanabilir sinyali birlikte değerlendirir."
        ),
        cv_profile=profile,
        strengths=_strengths(matched, semantic, evidence),
        risks=_risks(missing, keyword_score, evidence),
        coach_actions=_coach_actions(missing, matched),
    )
