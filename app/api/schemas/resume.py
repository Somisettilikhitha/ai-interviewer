from pydantic import BaseModel


class ResumeSummary(BaseModel):
    resume_id: str
    summary: dict
    extracted_preview: str
    file_name: str
