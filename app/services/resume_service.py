import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from app.core.config import settings
from app.core.security import new_id
from app.db.session import connect
from app.services.pdf_extractor import extract_pdf


def utcnow():
    return datetime.now(timezone.utc).isoformat()


def validate_resume(filename: str, content: bytes):
    if not filename.lower().endswith(".pdf"):
        raise ValueError("INVALID_EXTENSION")
    if not content.startswith(b"%PDF-"):
        raise ValueError("INVALID_SIGNATURE")
    if len(content) > settings.max_resume_bytes:
        raise ValueError("FILE_TOO_LARGE")
    if not content or len(content) < 100:
        raise ValueError("EMPTY_PDF")


def summarize(text: str) -> dict:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    lower = text.lower()
    skills = []
    known = [
        "python", "java", "javascript", "typescript", "react", "fastapi", "django",
        "sql", "postgresql", "mongodb", "aws", "docker", "kubernetes", "machine learning",
        "tensorflow", "pytorch", "git", "linux", "c++", "c#", "html", "css",
    ]
    for skill in known:
        if re.search(r"\b" + re.escape(skill) + r"\b", lower):
            skills.append(skill)
    sections = {}
    headings = ("education", "experience", "projects", "certifications", "skills")
    current = "summary"
    sections[current] = []
    for line in lines[:150]:
        heading = line.lower().strip(" :-")
        if heading in headings:
            current = heading
            sections.setdefault(current, [])
        else:
            sections[current].append(line)
    return {
        "skills": skills,
        "education": sections.get("education", [])[:8],
        "experience": sections.get("experience", [])[:8],
        "projects": sections.get("projects", [])[:8],
        "certifications": sections.get("certifications", [])[:8],
    }


def store_resume(interview_id: str, filename: str, content: bytes):
    validate_resume(filename, content)
    settings.storage_dir.mkdir(parents=True, exist_ok=True)
    resume_id = new_id()
    private_name = f"{resume_id}.pdf"
    path = settings.storage_dir / private_name
    path.write_bytes(content)
    try:
        text = extract_pdf(path)
    except Exception:
        path.unlink(missing_ok=True)
        raise ValueError("CORRUPT_PDF")
    if not text:
        path.unlink(missing_ok=True)
        raise ValueError("NO_TEXT")

    summary = summarize(text)
    file_hash = hashlib.sha256(content).hexdigest()
    with connect() as db:
        db.execute(
            "INSERT INTO resumes(id, interview_id, private_storage_key, extracted_text, summary_json, file_hash, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (resume_id, interview_id, str(path), text, json.dumps(summary), file_hash, utcnow()),
        )
    return resume_id, summary, text
