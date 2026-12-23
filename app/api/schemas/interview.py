from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class InterviewCreate(BaseModel):
    name: str = Field(min_length=1)
    target_role: str = Field(min_length=1)
    experience_level: Literal["Fresher", "0-2 years", "3-5 years", "5+ years"] = "Fresher"
    mode: Literal["text", "video"] = "text"

    @field_validator("name", "target_role")
    @classmethod
    def trim_required(cls, value: str):
        value = value.strip()
        if not value:
            raise ValueError("Field cannot be empty")
        return value


class InterviewSetupUpdate(BaseModel):
    target_role: str = Field(min_length=1)
    experience_level: Literal["Fresher", "0-2 years", "3-5 years", "5+ years"]
    mode: Literal["text", "video"]

    @field_validator("target_role")
    @classmethod
    def trim_role(cls, value: str):
        value = value.strip()
        if not value:
            raise ValueError("Target role cannot be empty")
        return value


class InterviewOut(BaseModel):
    id: str
    candidate_name: str
    target_role: str
    experience_level: str
    mode: str
    status: str
    current_question: int = 0
    question_count: int = 0


class QuestionAnswerSubmission(BaseModel):
    question_id: str = Field(min_length=1)
    answer: str


class InterviewAnswersSubmission(BaseModel):
    answers: list[QuestionAnswerSubmission] = Field(min_length=1)
