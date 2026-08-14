from __future__ import annotations

from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class Recommendation:
    title: str
    detail: str
    priority: str = "medium"

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class CVProfile:
    education: tuple[str, ...]
    experience: tuple[str, ...]
    projects: tuple[str, ...]
    certifications: tuple[str, ...]
    skills: tuple[str, ...]


@dataclass(frozen=True)
class AnalysisResult:
    overall_score: float
    semantic_score: float
    skill_score: float
    keyword_score: float
    evidence_score: float
    cv_skills: tuple[str, ...]
    job_skills: tuple[str, ...]
    matched_skills: tuple[str, ...]
    missing_skills: tuple[str, ...]
    keyword_rows: tuple[dict, ...]
    recommendations: tuple[Recommendation, ...]
    verdict: str
    summary: str
    cv_profile: CVProfile
    strengths: tuple[str, ...]
    risks: tuple[str, ...]
    coach_actions: tuple[str, ...]

    def to_dict(self) -> dict:
        data = asdict(self)
        data["recommendations"] = [r.to_dict() for r in self.recommendations]
        return data
