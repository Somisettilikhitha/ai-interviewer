import json

import pytest

from app.core.config import settings
from app.db.session import connect, init_db
from app.services.interview_service import (
    create_interview,
    get_interview,
    start_interview,
    submit_answers,
)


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


def test_get_interview_deduplicates_repeated_question_sequences(tmp_path, monkeypatch):
    interview_id = _seed_six_question_interview(tmp_path, monkeypatch)
    db = connect()
    try:
        db.executemany(
            "INSERT INTO interview_questions(id, interview_id, sequence_number, question_text, question_type) "
            "VALUES (?, ?, ?, ?, ?)",
            [
                (
                    f"duplicate-question-{number}",
                    interview_id,
                    number,
                    f"Question {number}",
                    "general",
                )
                for number in range(1, 7)
            ],
        )
    finally:
        db.close()

    interview = get_interview(interview_id)

    assert interview["question_count"] == 6
    assert interview["answered_question_count"] == 0
    assert [question["sequence_number"] for question in interview["questions"]] == list(
        range(1, 7)
    )


def test_start_interview_does_not_insert_questions_again(tmp_path, monkeypatch):
    interview_id = _seed_six_question_interview(tmp_path, monkeypatch)
    db = connect()
    try:
        count_before = db.execute(
            "SELECT COUNT(*) FROM interview_questions WHERE interview_id=?",
            (interview_id,),
        ).fetchone()[0]
    finally:
        db.close()

    plan = start_interview(interview_id)

    db = connect()
    try:
        count_after = db.execute(
            "SELECT COUNT(*) FROM interview_questions WHERE interview_id=?",
            (interview_id,),
        ).fetchone()[0]
    finally:
        db.close()

    assert len(plan) == 6
    assert count_after == count_before == 6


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


def test_submit_answers_accepts_deduplicated_questions(tmp_path, monkeypatch):
    interview_id = _seed_six_question_interview(tmp_path, monkeypatch)
    db = connect()
    try:
        db.executemany(
            "INSERT INTO interview_questions(id, interview_id, sequence_number, question_text, question_type) "
            "VALUES (?, ?, ?, ?, ?)",
            [
                (
                    f"duplicate-question-{number}",
                    interview_id,
                    number,
                    f"Question {number}",
                    "general",
                )
                for number in range(1, 7)
            ],
        )
    finally:
        db.close()

    questions = get_interview(interview_id)["questions"]
    answers = [
        {"question_id": question["id"], "answer": f"Answer {question['sequence_number']}"}
        for question in questions
    ]

    assert submit_answers(interview_id, answers) == {"complete": True}
    assert get_interview(interview_id)["answered_question_count"] == 6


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
