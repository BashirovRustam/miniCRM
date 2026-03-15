from typing import List
from pydantic import BaseModel, Field

from ..answer_option.schemas import AnswerOptionRead


class QuestionBase(BaseModel):
    text: str = Field(..., max_length=1000)
    quiz_id: int


class QuestionCreate(QuestionBase):
    pass


class QuestionUpdate(BaseModel):
    text: str | None = Field(None, max_length=1000)


class QuestionRead(QuestionBase):
    id: int

    class Config:
        from_attributes = True


class QuestionWithOptions(QuestionRead):
    answer_options: List[AnswerOptionRead] = []

    class Config:
        from_attributes = True
