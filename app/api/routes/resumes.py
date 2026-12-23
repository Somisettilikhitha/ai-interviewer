from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.core.auth import get_current_principal, require_interview_owner
from app.db.session import connect
from app.services.resume_service import store_resume

router = APIRouter(tags=["resumes"])


@router.post("/interviews/{interview_id}/resume")
async def upload(
    interview_id: str,
    file: UploadFile = File(...),
    principal: dict = Depends(get_current_principal),
):
    require_interview_owner(interview_id, principal)
    content = await file.read()
    try:
        resume_id, summary, text = store_resume(interview_id, file.filename or "", content)
    except ValueError as exc:
        messages = {
            "INVALID_EXTENSION": "Only PDF resume files are accepted.",
            "INVALID_SIGNATURE": "The file is not a valid PDF.",
            "FILE_TOO_LARGE": "The resume exceeds the 5 MB limit.",
            "EMPTY_PDF": "The PDF is empty or incomplete.",
            "CORRUPT_PDF": "The PDF could not be read.",
            "NO_TEXT": "No readable text was found. Image-only PDFs are not supported.",
        }
        code = str(exc)
        raise HTTPException(status_code=400, detail={"code": code, "message": messages.get(code, "Invalid resume.")})
    return {
        "resume_id": resume_id,
        "summary": summary,
        "extracted_preview": text[:1200],
    }


@router.get("/interviews/{interview_id}/resume/summary")
def summary(interview_id: str, principal: dict = Depends(get_current_principal)):
    require_interview_owner(interview_id, principal)
    with connect() as db:
        row = db.execute(
            "SELECT id, summary_json, extracted_text FROM resumes "
            "WHERE interview_id=? ORDER BY created_at DESC LIMIT 1",
            (interview_id,),
        ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Resume not found."})
    import json
    return {
        "resume_id": row["id"],
        "summary": json.loads(row["summary_json"]),
        "extracted_preview": row["extracted_text"][:1200],
    }
