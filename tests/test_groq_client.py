from app.core.config import settings
from app.integrations.groq_client import GroqClient


def test_fallback_questions_are_experience_specific_and_match_count(monkeypatch, caplog):
    monkeypatch.setattr(settings, "groq_api_key", "")
    levels = ("Fresher", "0-2 years", "3-5 years", "5+ years")

    plans = {
        level: GroqClient().generate_plan("Associate AI Engineer", level, [], 8)
        for level in levels
    }

    assert all(len(plan) == 8 for plan in plans.values())
    question_sets = {
        tuple(item["question"] for item in plan)
        for plan in plans.values()
    }
    assert len(question_sets) == len(levels)
    assert "GROQ_API_KEY is not configured" in caplog.text
