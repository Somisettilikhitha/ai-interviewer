from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.auth import router as auth_router
from app.api.routes.interviews import router as interviews_router
from app.api.routes.resumes import router as resumes_router
from app.api.routes.reports import router as reports_router
from app.core.config import settings

app = FastAPI(title="AI Interviewer", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(interviews_router, prefix="/api/v1")
app.include_router(resumes_router, prefix="/api/v1")
app.include_router(reports_router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")


@app.get("/health")
def health():
    return {"status": "ok"}
