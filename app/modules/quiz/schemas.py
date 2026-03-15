from datetime import datetime
from typing import List

from pydantic import BaseModel, Field

from ..question.schemas import QuestionWithOptions


class QuizBase(BaseModel):
    title: str = Field(..., max_length=255)
    description: str | None = Field(None, max_length=1000)


class QuizCreate(QuizBase):
    pass


class QuizUpdate(BaseModel):
    title: str | None = Field(None, max_length=255)
    description: str | None = Field(None, max_length=1000)
    is_active: bool | None = None


class QuizRead(QuizBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class QuizWithQuestions(QuizRead):
    questions: List[QuestionWithOptions] = []

    class Config:
        from_attributes = True


class QuizWithAttempts(QuizRead):
    quiz_attempts: list = []

    class Config:
        from_attributes = True


class QuizFull(QuizRead):
    questions: list = []
    quiz_attempts: list = []

    class Config:
        from_attributes = True
