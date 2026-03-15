from pydantic import BaseModel, Field


class AnswerOptionBase(BaseModel):
    text: str = Field(..., max_length=500)
    is_correct: bool = False
    question_id: int


class AnswerOptionCreate(AnswerOptionBase):
    pass


class AnswerOptionUpdate(BaseModel):
    text: str | None = Field(None, max_length=500)
    is_correct: bool | None = None


class AnswerOptionRead(AnswerOptionBase):
    id: int

    class Config:
        from_attributes = True


class AnswerOptionCreateWithoutCorrect(BaseModel):
    text: str = Field(..., max_length=500)
    question_id: int
