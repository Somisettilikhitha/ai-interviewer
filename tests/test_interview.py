import json

import pytest

from app.core.config import settings
from app.db.session import connect, init_db
from app.services.interview_service import create_interview, get_interview, submit_answers


def test_create_interview(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'test.db'}")
    interview_id = create_interview("Ada", "Python Developer", "Fresher", "text")
    assert isinstance(interview_id, str)
    assert len(interview_id) == 32


def _seed_six_question_interview(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "database_url", f"sqlite:///{tmp_path / 'questions.db'}")
    init_db()

    db = connect()
    try:
        db.execute(
            "INSERT INTO candidates(id, name, created_at) VALUES (?, ?, ?)",
            ("candidate-1", "Ada", "now"),
        )
        db.execute(
            "INSERT INTO interviews(id, candidate_id, target_role, experience_level, mode, status, created_at, question_plan) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                "interview-1",
                "candidate-1",
                "Python Developer",
                "Fresher",
                "text",
                "in_progress",
                "now",
                json.dumps([{"question": f"Question {number}"} for number in range(1, 7)]),
            ),
        )
        db.executemany(
            "INSERT INTO interview_questions(id, interview_id, sequence_number, question_text, question_type) "
            "VALUES (?, ?, ?, ?, ?)",
            [
                (f"question-{number}", "interview-1", number, f"Question {number}", "general")
                for number in range(1, 7)
            ],
        )
        db.commit()
    finally:
        db.close()

    return "interview-1"


def test_get_interview_includes_questions_in_sequence(tmp_path, monkeypatch):
    interview_id = _seed_six_question_interview(tmp_path, monkeypatch)
    interview = get_interview(interview_id)

    assert interview["questions"] == [
        {
            "id": f"question-{number}",
            "sequence_number": number,
            "question_text": f"Question {number}",
            "answer_text": None,
        }
        for number in range(1, 7)
    ]


def test_submit_answers_saves_the_full_batch(tmp_path, monkeypatch):
    interview_id = _seed_six_question_interview(tmp_path, monkeypatch)
    answers = [
        {"question_id": f"question-{number}", "answer": f"Answer {number}"}
        for number in range(1, 7)
    ]

    outcome = submit_answers(interview_id, answers)
    interview = get_interview(interview_id)

    assert outcome == {"complete": True}
    assert interview["answered_question_count"] == 6
    assert [question["answer_text"] for question in interview["questions"]] == [
        f"Answer {number}" for number in range(1, 7)
    ]


def test_submit_answers_rejects_incomplete_batch_without_saving(tmp_path, monkeypatch):
    interview_id = _seed_six_question_interview(tmp_path, monkeypatch)
    answers = [
        {"question_id": f"question-{number}", "answer": f"Answer {number}"}
        for number in range(1, 6)
    ]

    with pytest.raises(ValueError, match="ANSWERS_REQUIRED"):
        submit_answers(interview_id, answers)

    db = connect()
    try:
        saved = db.execute(
            "SELECT COUNT(*) FROM interview_answers WHERE interview_id=?",
            (interview_id,),
        ).fetchone()[0]
    finally:
        db.close()
    assert saved == 0
