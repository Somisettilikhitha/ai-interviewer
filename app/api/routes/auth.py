from fastapi import APIRouter, Depends, HTTPException

from app.api.schemas.auth import AccountCreate, Credentials
from app.core.auth import (
    authenticate,
    create_account,
    create_demo_session,
    get_current_principal,
    revoke_session,
)

router = APIRouter(tags=["authentication"])


@router.post("/auth/signup", status_code=201)
def signup(payload: AccountCreate):
    try:
        return create_account(payload.email, payload.password, payload.name)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/auth/login")
def login(payload: Credentials):
    try:
        return authenticate(payload.email, payload.password)
    except ValueError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc


@router.post("/auth/demo")
def demo():
    return create_demo_session()


@router.get("/auth/me")
def me(principal: dict = Depends(get_current_principal)):
    return {
        "user": {
            "id": principal["user_id"],
            "email": principal["email"],
            "name": principal["name"],
        }
        if principal["user_id"]
        else None,
        "is_demo": principal["is_demo"],
    }


@router.delete("/auth/session")
def logout(principal: dict = Depends(get_current_principal)):
    revoke_session(principal["session_id"])
    return {"logged_out": True}
