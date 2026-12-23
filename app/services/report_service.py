import json
from datetime import datetime, timezone

from app.core.security import new_id
from app.db.session import connect
from app.services.evaluation_service import WEIGHTS, evaluate_answer


def utcnow():
    return datetime.now(timezone.utc).isoformat()


def outcome(score: float) -> str:
    if score >= 80:
        return "Strong"
    if score >= 65:
        return "Good foundation"
    if score >= 50:
        return "Developing"
    return "Needs Improvement"


def complete_interview(interview_id: str) -> dict:
    with connect() as db:
        row = db.execute(
            "SELECT i.*, c.name AS candidate_name FROM interviews i "
            "JOIN candidates c ON c.id=i.candidate_id WHERE i.id=?",
            (interview_id,),
        ).fetchone()
        answers = db.execute(
            "SELECT q.question_text, q.question_type, a.answer_text "
            "FROM interview_questions q JOIN interview_answers a ON a.question_id=q.id "
            "WHERE q.interview_id=? ORDER BY q.sequence_number",
            (interview_id,),
        ).fetchall()

    if not row:
        raise KeyError("INTERVIEW_NOT_FOUND")

    feedback = []
    category_totals = {name: [] for name in WEIGHTS}
    for item in answers:
        result = evaluate_answer(item["answer_text"], item["question_text"])
        feedback.append({
            "question": item["question_text"],
            "answer": item["answer_text"],
            "score": result["score"],
            "feedback": result["evidence"],
        })
        category_totals["Technical / role knowledge"].append(result["score"])
        category_totals["Communication"].append(result["score"] * 0.9)
        category_totals["Practical application"].append(result["score"] * 0.95)
        category_totals["Resume / project understanding"].append(
            result["score"] if item["question_type"] in ("resume_project", "resume_skill") else result["score"] * 0.85
        )
        category_totals["Problem-solving"].append(
            result["score"] if item["question_type"] in ("scenario", "problem_solving") else result["score"] * 0.9
        )

    category_scores = {}
    weighted = 0.0
    for name, weight in WEIGHTS.items():
        values = category_totals[name] or [50]
        score = round(sum(values) / len(values), 1)
        category_scores[name] = {
            "score": score,
            "rationale": "Based on the relevance, detail, and evidence in the submitted answers.",
        }
        weighted += score * weight
    overall = round(weighted, 1)
    all_scores = [item["score"] for item in feedback]
    strengths = [
        "You provided relevant explanations in several answers."
        if all_scores and sum(all_scores) / len(all_scores) >= 65
        else "You engaged with the practice questions and showed some relevant context."
    ]
    improvement = [
        "Add concrete examples, trade-offs, and measurable project outcomes.",
        "Structure longer answers by stating the approach, implementation, and result.",
    ]
    report = {
        "candidate_name": row["candidate_name"],
        "target_role": row["target_role"],
        "interview_mode": row["mode"],
        "completion_date": utcnow(),
        "overall_score": overall,
        "outcome_band": outcome(overall),
        "category_scores": category_scores,
        "strengths": strengths,
        "improvement_areas": improvement,
        "suggested_topics": [row["target_role"], "Interview structure", "Resume projects"],
        "question_feedback": feedback,
        "disclaimer": "This is automated practice feedback based on answer detail and question type, not a real hiring decision.",
    }
    with connect() as db:
        db.execute("UPDATE interviews SET status='completed', completed_at=? WHERE id=?", (utcnow(), interview_id))
        db.execute(
            "INSERT INTO evaluations(id,interview_id,category_scores_json,overall_score,outcome_band,feedback_json,created_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                new_id(),
                interview_id,
                json.dumps(category_scores),
                overall,
                outcome(overall),
                json.dumps(report),
                utcnow(),
            ),
        )
    return report


def get_report(interview_id: str):
    with connect() as db:
        row = db.execute(
            "SELECT feedback_json FROM evaluations WHERE interview_id=? ORDER BY created_at DESC LIMIT 1",
            (interview_id,),
        ).fetchone()
    return json.loads(row["feedback_json"]) if row else None
