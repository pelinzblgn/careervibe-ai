from src.services.analysis_service import analyze_match
from src.services.coach_service import CoachContext, answer_question, suggested_questions


def _context():
    result = analyze_match(
        "Python SQL Pandas scikit-learn Git ile machine learning projesi geliştirdim ve doğruluğu %15 artırdım.",
        "Python SQL Machine Learning Pandas scikit-learn Docker Kubernetes Git deneyimi aranıyor.",
    )
    return CoachContext("Junior AI Engineer", "TechNova", "cv.pdf", result)


def test_coach_suggestions():
    assert len(suggested_questions(_context())) == 4


def test_coach_application_answer_uses_score():
    answer = answer_question("Bu ilana başvurmalı mıyım?", _context())
    assert "genel uyum" in answer.lower()
    assert "Junior AI Engineer" in answer


def test_coach_missing_skills_answer():
    answer = answer_question("En kritik eksiklerim neler?", _context())
    assert "Docker" in answer or "Kubernetes" in answer


def test_coach_interview_answer():
    answer = answer_question("Mülakata nasıl hazırlanmalıyım?", _context())
    assert "STAR" in answer
