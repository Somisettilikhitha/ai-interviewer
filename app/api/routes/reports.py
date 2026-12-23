from fastapi import APIRouter, Depends, HTTPException

from app.core.auth import get_current_principal, require_interview_owner
from app.db.session import connect
from app.services.report_service import complete_interview, get_report

router = APIRouter(tags=["reports"])


@router.post("/interviews/{interview_id}/complete")
def complete(interview_id: str, principal: dict = Depends(get_current_principal)):
    require_interview_owner(interview_id, principal)
    try:
        return complete_interview(interview_id)
    except KeyError:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Interview not found."})


@router.get("/interviews/{interview_id}/report")
def report(interview_id: str, principal: dict = Depends(get_current_principal)):
    require_interview_owner(interview_id, principal)
    data = get_report(interview_id)
    if not data:
        raise HTTPException(status_code=404, detail={"code": "REPORT_NOT_READY", "message": "Complete the interview first."})
    return data


@router.delete("/interviews/{interview_id}")
def delete_interview(interview_id: str, principal: dict = Depends(get_current_principal)):
    require_interview_owner(interview_id, principal)
    with connect() as db:
        db.execute("DELETE FROM interview_answers WHERE interview_id=?", (interview_id,))
        db.execute("DELETE FROM interview_questions WHERE interview_id=?", (interview_id,))
        db.execute("DELETE FROM resume_chunks WHERE interview_id=?", (interview_id,))
        db.execute("DELETE FROM evaluations WHERE interview_id=?", (interview_id,))
        resumes = db.execute("SELECT private_storage_key FROM resumes WHERE interview_id=?", (interview_id,)).fetchall()
        db.execute("DELETE FROM resumes WHERE interview_id=?", (interview_id,))
        db.execute("DELETE FROM interviews WHERE id=?", (interview_id,))
    for resume in resumes:
        try:
            from pathlib import Path
            Path(resume["private_storage_key"]).unlink(missing_ok=True)
        except Exception:
            pass
    return {"deleted": True}
