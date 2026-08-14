from __future__ import annotations

import json

from src.core.database import get_connection
from src.domain.models import AnalysisResult


def save_analysis(
    result: AnalysisResult,
    cv_name: str,
    job_title: str,
    company: str = "",
) -> int:
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO analyses (
                cv_name, job_title, company,
                overall_score, semantic_score, skill_score, keyword_score,
                matched_skills_json, missing_skills_json, recommendations_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                cv_name,
                job_title,
                company,
                result.overall_score,
                result.semantic_score,
                result.skill_score,
                result.keyword_score,
                json.dumps(result.matched_skills, ensure_ascii=False),
                json.dumps(result.missing_skills, ensure_ascii=False),
                json.dumps(
                    [r.to_dict() for r in result.recommendations],
                    ensure_ascii=False,
                ),
            ),
        )
        conn.commit()
        return int(cursor.lastrowid)


def list_analyses(limit: int = 100) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, created_at, cv_name, job_title, company,
                   overall_score, semantic_score, skill_score, keyword_score
            FROM analyses
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]


def delete_all() -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM analyses")
        conn.commit()
