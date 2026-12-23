import json
from datetime import datetime, timezone

from app.core.security import new_id
from app.db.session import connect
from app.integrations.groq_client import GroqClient
from app.services.chunking_service import chunk_text
from app.services.retrieval_service import retrieve


def utcnow():
    return datetime.now(timezone.utc).isoformat()


def create_interview(
    name: str, role: str, experience: str, mode: str, owner_id: str | None = None
) -> str:
    with connect() as db:
        candidate_id = new_id()
        interview_id = new_id()
        db.execute(
            "INSERT INTO candidates(id, name, created_at) VALUES (?, ?, ?)",
            (candidate_id, name, utcnow()),
        )
        db.execute(
            "INSERT INTO interviews(id, candidate_id, target_role, experience_level, mode, status, created_at, owner_id) "
            "VALUES (?, ?, ?, ?, ?, 'setup', ?, ?)",
            (interview_id, candidate_id, role, experience, mode, utcnow(), owner_id),
        )
    return interview_id


def _get_interview_questions(db, interview_id: str):
    return db.execute(
        "SELECT id, interview_id, sequence_number, question_text, question_type, "
        "skill_area, difficulty, answer_text FROM ("
        "SELECT q.id, q.interview_id, q.sequence_number, q.question_text, "
        "q.question_type, q.skill_area, q.difficulty, a.answer_text, "
        "ROW_NUMBER() OVER ("
        "PARTITION BY q.sequence_number "
        "ORDER BY CASE WHEN a.id IS NULL THEN 1 ELSE 0 END, q.rowid"
        ") AS row_number FROM interview_questions q "
        "LEFT JOIN interview_answers a ON a.question_id=q.id "
        "WHERE q.interview_id=?"
        ") WHERE row_number=1 ORDER BY sequence_number",
        (interview_id,),
    ).fetchall()


def get_interview(interview_id: str):
    with connect() as db:
        row = db.execute(
            "SELECT i.*, c.name AS candidate_name FROM interviews i "
            "JOIN candidates c ON c.id = i.candidate_id WHERE i.id = ?",
            (interview_id,),
        ).fetchone()
        if not row:
            return None
        question_rows = _get_interview_questions(db, interview_id)
    result = dict(row)
    plan = json.loads(result["question_plan"])
    result["question_count"] = len(plan) or len(question_rows)
    answered = sum(question["answer_text"] is not None for question in question_rows)
    current = next(
        (question for question in question_rows if question["answer_text"] is None),
        None,
    )
    result["current_question"] = min(answered + 1, result["question_count"]) if result["status"] == "in_progress" else 0
    result["current_question_text"] = current["question_text"] if current else None
    result["answered_question_count"] = answered
    result["questions"] = [
        {
            "id": question["id"],
            "sequence_number": question["sequence_number"],
            "question_text": question["question_text"],
            "answer_text": question["answer_text"],
        }
        for question in question_rows
    ]
    return result


def start_interview(interview_id: str, question_count: int = 6):
    with connect() as db:
        row = db.execute(
            "SELECT i.*, c.name FROM interviews i JOIN candidates c ON c.id=i.candidate_id WHERE i.id=?",
            (interview_id,),
        ).fetchone()
        resume = db.execute(
            "SELECT extracted_text, id FROM resumes WHERE interview_id=? ORDER BY created_at DESC LIMIT 1",
            (interview_id,),
        ).fetchone()
    if not row:
        raise KeyError("INTERVIEW_NOT_FOUND")
    existing_plan = json.loads(row["question_plan"] or "[]")
    if existing_plan:
        return existing_plan
    if row["status"] != "setup":
        raise ValueError("INTERVIEW_NOT_IN_SETUP")
    if not resume:
        raise ValueError("RESUME_REQUIRED")

    resume_id = resume["id"]
    resume_text = resume["extracted_text"]

    if not resume_text or not resume_text.strip():
        raise ValueError("RESUME_TEXT_EMPTY")

    with connect() as db:
        existing = db.execute(
            "SELECT COUNT(*) FROM resume_chunks WHERE interview_id=?", (interview_id,)
        ).fetchone()[0]
        if not existing:
            for chunk in chunk_text(resume_text):
                db.execute(
                    "INSERT INTO resume_chunks(id,resume_id,interview_id,page_number,section,chunk_text,embedding_reference) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (new_id(), resume_id, interview_id, None, chunk["section"], chunk["chunk_text"], None),
                )

    context = retrieve(interview_id, f"{row['target_role']} {row['experience_level']}", limit=6)
    plan = GroqClient().generate_plan(
        row["target_role"], row["experience_level"], context, question_count
    )
    with connect() as db:
        updated = db.execute(
            "UPDATE interviews SET status='in_progress', question_plan=? "
            "WHERE id=? AND status='setup' AND question_plan='[]'",
            (json.dumps(plan), interview_id),
        )
        if updated.rowcount != 1:
            current = db.execute(
                "SELECT question_plan FROM interviews WHERE id=?",
                (interview_id,),
            ).fetchone()
            if current and current["question_plan"]:
                return json.loads(current["question_plan"])
            raise ValueError("INTERVIEW_NOT_IN_SETUP")
        for index, item in enumerate(plan, 1):
            db.execute(
                "INSERT INTO interview_questions(id,interview_id,sequence_number,question_text,question_type,skill_area,difficulty) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    new_id(),
                    interview_id,
                    index,
                    item["question"],
                    item["question_type"],
                    item.get("skill_area"),
                    item.get("difficulty"),
                ),
            )
    return plan


def submit_answer(interview_id: str, answer: str):
    answer = answer.strip()
    if not answer:
        raise ValueError("EMPTY_ANSWER")
    with connect() as db:
        questions = _get_interview_questions(db, interview_id)
        question = next(
            (item for item in questions if item["answer_text"] is None),
            None,
        )
        if not question:
            raise ValueError("NO_CURRENT_QUESTION")
        db.execute(
            "INSERT INTO interview_answers(id,question_id,interview_id,answer_text,created_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (new_id(), question["id"], interview_id, answer, utcnow()),
        )

    with connect() as db:
        questions = _get_interview_questions(db, interview_id)
        unanswered = [
            item for item in questions if item["answer_text"] is None
        ]
    if unanswered:
        return {"complete": False, "next_question": dict(unanswered[0])}
    return {"complete": True, "next_question": None}


def submit_answers(interview_id: str, answers: list[dict[str, str]]):
    answer_by_question = {}
    for item in answers:
        question_id = item["question_id"]
        answer = item["answer"].strip()
        if not answer:
            raise ValueError("EMPTY_ANSWER")
        if question_id in answer_by_question:
            raise ValueError("DUPLICATE_ANSWER")
        answer_by_question[question_id] = answer

    with connect() as db:
        interview = db.execute(
            "SELECT status FROM interviews WHERE id=?",
            (interview_id,),
        ).fetchone()
        if not interview:
            raise KeyError("INTERVIEW_NOT_FOUND")
        if interview["status"] != "in_progress":
            raise ValueError("INTERVIEW_NOT_IN_PROGRESS")

        questions = _get_interview_questions(db, interview_id)
        question_ids = {question["id"] for question in questions}
        if not question_ids or set(answer_by_question) != question_ids:
            raise ValueError("ANSWERS_REQUIRED")

        for question in questions:
            existing = db.execute(
                "SELECT id FROM interview_answers WHERE question_id=? ORDER BY created_at DESC LIMIT 1",
                (question["id"],),
            ).fetchone()
            if existing:
                db.execute(
                    "UPDATE interview_answers SET answer_text=?, created_at=? WHERE id=?",
                    (answer_by_question[question["id"]], utcnow(), existing["id"]),
                )
            else:
                db.execute(
                    "INSERT INTO interview_answers(id,question_id,interview_id,answer_text,created_at) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (
                        new_id(),
                        question["id"],
                        interview_id,
                        answer_by_question[question["id"]],
                        utcnow(),
                    ),
                )

    return {"complete": True}
