import sqlite3
from uuid import uuid4

from fastapi.testclient import TestClient

from app.core.config import settings
from app.db.session import connect, init_db
from app.main import app
from app.services.interview_service import create_interview


client = TestClient(app)


def create_account():
    response = client.post(
        "/api/v1/auth/signup",
        json={
            "name": "Test Candidate",
            "email": f"{uuid4().hex}@example.test",
            "password": "secure-test-password",
            "confirm_password": "secure-test-password",
        },
    )
    assert response.status_code == 201
    return response.json()


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_create_validation(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "database_url", f"sqlite:///{tmp_path / 'validation.db'}")
    init_db()
    session = create_account()
    response = client.post("/api/v1/interviews", json={
        "name": " ",
        "target_role": "Developer",
    }, headers={"Authorization": f"Bearer {session['access_token']}"})
    assert response.status_code == 422


def test_authentication_and_interview_ownership(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "database_url", f"sqlite:///{tmp_path / 'auth.db'}")
    init_db()
    mismatch = client.post(
        "/api/v1/auth/signup",
        json={
            "name": "Test Candidate",
            "email": f"{uuid4().hex}@example.test",
            "password": "secure-test-password",
            "confirm_password": "different-test-password",
        },
    )
    assert mismatch.status_code == 422
    first = create_account()
    email = first["user"]["email"]

    bad_login = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "wrong-password"},
    )
    assert bad_login.status_code == 401
    valid_login = client.post(
        "/api/v1/auth/login",
        json={"email": email.upper(), "password": "secure-test-password"},
    )
    assert valid_login.status_code == 200
    assert valid_login.json()["user"]["email"] == email

    unauthenticated = client.post(
        "/api/v1/interviews",
        json={"name": "Ada", "target_role": "Developer"},
    )
    assert unauthenticated.status_code == 401

    first_headers = {"Authorization": f"Bearer {first['access_token']}"}
    created = client.post(
        "/api/v1/interviews",
        json={"name": "Ada", "target_role": "Developer"},
        headers=first_headers,
    )
    assert created.status_code == 201
    interview_id = created.json()["id"]
    configured = client.patch(
        f"/api/v1/interviews/{interview_id}/setup",
        json={
            "target_role": "Python Developer",
            "experience_level": "0-2 years",
            "mode": "text",
        },
        headers=first_headers,
    )
    assert configured.status_code == 200
    assert client.get(
        f"/api/v1/interviews/{interview_id}", headers=first_headers
    ).json()["target_role"] == "Python Developer"

    second = create_account()
    second_headers = {"Authorization": f"Bearer {second['access_token']}"}
    other_user_response = client.get(
        f"/api/v1/interviews/{interview_id}", headers=second_headers
    )
    assert other_user_response.status_code == 404

    own_response = client.get(
        f"/api/v1/interviews/{interview_id}", headers=first_headers
    )
    assert own_response.status_code == 200

    demo = client.post("/api/v1/auth/demo")
    assert demo.status_code == 200
    demo_headers = {"Authorization": f"Bearer {demo.json()['access_token']}"}
    demo_interview = client.post(
        "/api/v1/interviews",
        json={"name": "Demo Candidate", "target_role": "Developer"},
        headers=demo_headers,
    )
    assert demo_interview.status_code == 201
    assert client.get(
        f"/api/v1/interviews/{demo_interview.json()['id']}",
        headers=first_headers,
    ).status_code == 404
    assert client.get(
        f"/api/v1/interviews/{demo_interview.json()['id']}",
        headers=demo_headers,
    ).status_code == 200

    logged_out = client.delete("/api/v1/auth/session", headers=first_headers)
    assert logged_out.status_code == 200
    assert client.get("/api/v1/auth/me", headers=first_headers).status_code == 401


def test_existing_database_gets_owner_column(tmp_path, monkeypatch):
    database_path = tmp_path / "legacy.db"
    monkeypatch.setattr(settings, "database_url", f"sqlite:///{database_path}")
    with sqlite3.connect(database_path) as db:
        db.execute(
            "CREATE TABLE interviews ("
            "id TEXT PRIMARY KEY, candidate_id TEXT NOT NULL, target_role TEXT NOT NULL, "
            "experience_level TEXT NOT NULL, mode TEXT NOT NULL, status TEXT NOT NULL, "
            "created_at TEXT NOT NULL, completed_at TEXT, question_plan TEXT NOT NULL DEFAULT '[]')"
        )

    init_db()

    with connect() as db:
        columns = {row["name"] for row in db.execute("PRAGMA table_info(interviews)")}
    assert "owner_id" in columns


def test_submit_all_interview_answers(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "database_url", f"sqlite:///{tmp_path / 'answers.db'}")
    init_db()
    session = create_account()
    interview_id = create_interview(
        "Ada",
        "Python Developer",
        "Fresher",
        "text",
        session["user"]["id"],
    )

    db = connect()
    try:
        db.execute(
            "UPDATE interviews SET status='in_progress' WHERE id=?",
            (interview_id,),
        )
        db.executemany(
            "INSERT INTO interview_questions(id, interview_id, sequence_number, question_text, question_type) "
            "VALUES (?, ?, ?, ?, ?)",
            [
                (f"question-{number}", interview_id, number, f"Question {number}", "general")
                for number in range(1, 7)
            ],
        )
        db.commit()
    finally:
        db.close()

    response = client.post(
        f"/api/v1/interviews/{interview_id}/answers",
        json={
            "answers": [
                {"question_id": f"question-{number}", "answer": f"Answer {number}"}
                for number in range(1, 7)
            ]
        },
        headers={"Authorization": f"Bearer {session['access_token']}"},
    )

    assert response.status_code == 200
    assert response.json() == {"complete": True}
