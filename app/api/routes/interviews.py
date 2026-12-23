from fastapi import APIRouter, Depends, HTTPException

from app.api.schemas.interview import (
    InterviewAnswersSubmission,
    InterviewCreate,
    InterviewOut,
    InterviewSetupUpdate,
)
from app.core.auth import get_current_principal, require_interview_owner
from app.db.session import connect, init_db
from app.services.interview_service import (
    create_interview,
    get_interview,
    start_interview,
    submit_answer,
    submit_answers,
)

router = APIRouter(tags=["interviews"])
init_db()


@router.post("/interviews", status_code=201)
def create(payload: InterviewCreate, principal: dict = Depends(get_current_principal)):
    interview_id = create_interview(
        payload.name,
        payload.target_role,
        payload.experience_level,
        payload.mode,
        principal["owner_id"],
    )
    return {"id": interview_id, "status": "setup"}


@router.get("/interviews/{interview_id}")
def status(interview_id: str, principal: dict = Depends(get_current_principal)):
    require_interview_owner(interview_id, principal)
    data = get_interview(interview_id)
    if not data:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Interview not found."})
    return data


@router.patch("/interviews/{interview_id}/setup")
def update_setup(
    interview_id: str,
    payload: InterviewSetupUpdate,
    principal: dict = Depends(get_current_principal),
):
    require_interview_owner(interview_id, principal)
    with connect() as db:
        row = db.execute(
            "SELECT status FROM interviews WHERE id=? AND owner_id=?",
            (interview_id, principal["owner_id"]),
        ).fetchone()
        if not row:
            raise HTTPException(
                status_code=404,
                detail={"code": "NOT_FOUND", "message": "Interview not found."},
            )
        if row["status"] != "setup":
            raise HTTPException(
                status_code=409,
                detail={
                    "code": "SETUP_CLOSED",
                    "message": "Interview setup can no longer be changed.",
                },
            )
        updated = db.execute(
            "UPDATE interviews SET target_role=?, experience_level=?, mode=? "
            "WHERE id=? AND owner_id=? AND status='setup'",
            (
                payload.target_role,
                payload.experience_level,
                payload.mode,
                interview_id,
                principal["owner_id"],
            ),
        )
        if updated.rowcount != 1:
            raise HTTPException(
                status_code=409,
                detail={
                    "code": "SETUP_CLOSED",
                    "message": "Interview setup can no longer be changed.",
                },
            )
    return {"id": interview_id, "status": "setup"}


@router.post("/interviews/{interview_id}/start")
def start(
    interview_id: str,
    payload: dict | None = None,
    principal: dict = Depends(get_current_principal),
):
    require_interview_owner(interview_id, principal)
    question_count = payload.get("question_count", 6) if payload else 6
    if question_count < 5 or question_count > 8:
        raise HTTPException(status_code=400, detail={"code": "INVALID_LENGTH", "message": "Choose 5–8 questions."})
    try:
        plan = start_interview(interview_id, question_count)
    except KeyError:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Interview not found."})
    except ValueError as exc:
        raise HTTPException(status_code=400, detail={"code": str(exc), "message": "Upload a readable PDF resume before starting."})
    with_resume = get_interview(interview_id)
    return {"plan": plan, "current_question": plan[0], "interview": with_resume}


@router.post("/interviews/{interview_id}/messages")
def message(
    interview_id: str,
    answer: dict,
    principal: dict = Depends(get_current_principal),
):
    require_interview_owner(interview_id, principal)
    text = answer.get("answer", "")
    try:
        return submit_answer(interview_id, text)
    except ValueError as exc:
        code = str(exc)
        raise HTTPException(status_code=400, detail={"code": code, "message": "A valid answer is required."})


@router.post("/interviews/{interview_id}/answers")
def submit_interview_answers(
    interview_id: str,
    payload: InterviewAnswersSubmission,
    principal: dict = Depends(get_current_principal),
):
    require_interview_owner(interview_id, principal)
    try:
        return submit_answers(
            interview_id,
            [answer.model_dump() for answer in payload.answers],
        )
    except KeyError:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Interview not found."})
    except ValueError as exc:
        code = str(exc)
        messages = {
            "EMPTY_ANSWER": "Please answer every question before submitting.",
            "ANSWERS_REQUIRED": "Submit one answer for every interview question.",
            "DUPLICATE_ANSWER": "Each interview question can only have one answer.",
            "INTERVIEW_NOT_IN_PROGRESS": "This interview is not accepting answers.",
        }
        raise HTTPException(
            status_code=400,
            detail={"code": code, "message": messages.get(code, "The answers could not be submitted.")},
        )
