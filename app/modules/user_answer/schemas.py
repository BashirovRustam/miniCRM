from typing import TYPE_CHECKING

from pydantic import BaseModel

if TYPE_CHECKING:
    from ..quiz_attempt.schemas import QuizAttemptRead
    from ..question.schemas import QuestionRead
    from ..answer_option.schemas import AnswerOptionRead


class UserAnswerBase(BaseModel):
    attempt_id: int
    question_id: int
    selected_option_id: int


class UserAnswerCreate(UserAnswerBase):
    pass


class UserAnswerRead(UserAnswerBase):
    id: int

    class Config:
        from_attributes = True


class UserAnswerWithDetails(UserAnswerRead):
    attempt: dict = {}
    question: dict = {}
    selected_option: dict = {}

    class Config:
        from_attributes = True


class UserAnswerBatch(BaseModel):
    answers: list[UserAnswerCreate]
