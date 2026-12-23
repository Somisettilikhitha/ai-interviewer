from app.services.resume_service import summarize, validate_resume
import pytest


def test_resume_extension_and_signature():
    with pytest.raises(ValueError):
        validate_resume("resume.txt", b"%PDF-test")
    with pytest.raises(ValueError):
        validate_resume("resume.pdf", b"not-a-pdf")


def test_summary_does_not_invent_skills():
    summary = summarize("Projects\nBuilt a weather dashboard.\nEducation\nUniversity")
    assert summary["skills"] == []
