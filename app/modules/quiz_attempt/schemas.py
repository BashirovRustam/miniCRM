from datetime import datetime
from typing import TYPE_CHECKING

from pydantic import BaseModel, Field

if TYPE_CHECKING:
    from ..user.schemas import UserRead
    from ..quiz.schemas import QuizRead
    from ..user_answer.schemas import UserAnswerRead


class QuizAttemptBase(BaseModel):
    user_id: int
    quiz_id: int


class QuizAttemptCreate(QuizAttemptBase):
    pass


class QuizAttemptUpdate(BaseModel):
    finished_at: datetime | None = None
    score: float | None = None


class QuizAttemptRead(QuizAttemptBase):
    id: int
    started_at: datetime
    finished_at: datetime | None
    score: float | None

    class Config:
        from_attributes = True


class QuizAttemptWithDetails(QuizAttemptRead):
    user: dict = {}
    quiz: dict = {}
    user_answers: list = []

    class Config:
        from_attributes = True


class QuizAttemptStart(BaseModel):
    quiz_id: int


class QuizAttemptFinish(BaseModel):
    score: float = Field(..., ge=0, le=100)


class QuizAttemptStartResponse(BaseModel):
    attempt_id: int
    message: str
    quiz_id: int
    started_at: datetime


class QuizAttemptFinishResponse(BaseModel):
    attempt_id: int
    user_id: int
    quiz_id: int
    total_questions: int
    correct_answers: int
    score_percentage: float
    finished_at: datetime
    message: str
    answer_details: list = []
