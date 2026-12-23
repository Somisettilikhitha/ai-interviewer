import sqlite3
from pathlib import Path
from urllib.parse import urlparse

from app.core.config import settings


def get_db_path() -> Path:
    url = urlparse(settings.database_url)
    path = Path(url.path.lstrip("/")) if url.scheme == "sqlite" else Path("data/app.db")
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def connect():
    connection = sqlite3.connect(get_db_path(), check_same_thread=False)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with connect() as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS candidates (
                id TEXT PRIMARY KEY, name TEXT NOT NULL, created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS interviews (
                id TEXT PRIMARY KEY, candidate_id TEXT NOT NULL, target_role TEXT NOT NULL,
                experience_level TEXT NOT NULL, mode TEXT NOT NULL, status TEXT NOT NULL,
                created_at TEXT NOT NULL, completed_at TEXT,
                question_plan TEXT NOT NULL DEFAULT '[]',
                owner_id TEXT,
                FOREIGN KEY(candidate_id) REFERENCES candidates(id)
            );
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY, email TEXT NOT NULL UNIQUE, display_name TEXT NOT NULL,
                password_hash TEXT NOT NULL, created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS auth_sessions (
                id TEXT PRIMARY KEY, user_id TEXT,
                token_hash TEXT NOT NULL UNIQUE, expires_at REAL NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(user_id) REFERENCES users(id)
            );
            CREATE TABLE IF NOT EXISTS resumes (
                id TEXT PRIMARY KEY, interview_id TEXT NOT NULL,
                private_storage_key TEXT NOT NULL, extracted_text TEXT NOT NULL DEFAULT '',
                summary_json TEXT NOT NULL DEFAULT '{}', file_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS resume_chunks (
                id TEXT PRIMARY KEY, resume_id TEXT NOT NULL, interview_id TEXT NOT NULL,
                page_number INTEGER, section TEXT, chunk_text TEXT NOT NULL,
                embedding_reference TEXT
            );
            CREATE TABLE IF NOT EXISTS interview_questions (
                id TEXT PRIMARY KEY, interview_id TEXT NOT NULL, sequence_number INTEGER NOT NULL,
                question_text TEXT NOT NULL, question_type TEXT NOT NULL,
                skill_area TEXT, difficulty TEXT
            );
            CREATE TABLE IF NOT EXISTS interview_answers (
                id TEXT PRIMARY KEY, question_id TEXT NOT NULL, interview_id TEXT NOT NULL,
                answer_text TEXT NOT NULL, created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS evaluations (
                id TEXT PRIMARY KEY, interview_id TEXT NOT NULL,
                category_scores_json TEXT NOT NULL, overall_score REAL NOT NULL,
                outcome_band TEXT NOT NULL, feedback_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )
        interview_columns = {
            row["name"] for row in db.execute("PRAGMA table_info(interviews)")
        }
        if "owner_id" not in interview_columns:
            db.execute("ALTER TABLE interviews ADD COLUMN owner_id TEXT")
        user_columns = {row["name"] for row in db.execute("PRAGMA table_info(users)")}
        if "display_name" not in user_columns:
            db.execute(
                "ALTER TABLE users ADD COLUMN display_name TEXT NOT NULL DEFAULT ''"
            )
