from typing import Any
from pydantic import BaseModel


class CategoryScore(BaseModel):
    score: float
    rationale: str


class Report(BaseModel):
    candidate_name: str
    target_role: str
    interview_mode: str
    completion_date: str
    overall_score: float
    outcome_band: str
    category_scores: dict[str, CategoryScore]
    strengths: list[str]
    improvement_areas: list[str]
    suggested_topics: list[str]
    question_feedback: list[dict[str, Any]]
    disclaimer: str
