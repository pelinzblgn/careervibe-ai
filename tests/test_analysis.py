from src.services.analysis_service import analyze_match, detect_skills


def test_skill_detection():
    skills = detect_skills("Python SQL Docker Git ile projeler geliştirdim.")
    assert "Python" in skills
    assert "SQL" in skills
    assert "Docker" in skills
    assert "Git" in skills


def test_analysis_score_is_valid():
    cv = """
    Python SQL Pandas scikit-learn Git Docker ile projeler geliştirdim.
    Machine Learning modelleri ve REST API entegrasyonları yaptım.
    Model doğruluğunu %18 artırdım.
    """
    job = """
    Python, SQL, Machine Learning, scikit-learn ve Docker bilen aday aranıyor.
    REST API ve Git deneyimi bekleniyor.
    """
    result = analyze_match(cv, job)
    assert 0 <= result.overall_score <= 100
    assert 0 <= result.evidence_score <= 100
    assert result.skill_score > 50
    assert "Python" in result.matched_skills


def test_missing_skill_detection():
    result = analyze_match(
        "Python ve SQL kullanıyorum. Proje geliştirdim ve performansı %10 artırdım.",
        "Python, SQL, Docker ve Kubernetes deneyimi aranıyor.",
    )
    assert "Docker" in result.missing_skills
    assert "Kubernetes" in result.missing_skills


def test_coach_actions_are_generated():
    result = analyze_match(
        "Python SQL ile veri analizi projeleri geliştirdim.",
        "Python SQL Docker Machine Learning deneyimi aranıyor.",
    )
    assert len(result.coach_actions) >= 3
    assert len(result.strengths) >= 1
