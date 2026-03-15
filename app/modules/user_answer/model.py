from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.modules.quiz_attempt.model import QuizAttempt
    from app.modules.question.model import Question
    from app.modules.answer_option.model import AnswerOption


class UserAnswer(Base):
    __tablename__ = "user_answers"

    id: Mapped[int] = mapped_column(primary_key=True)
    attempt_id: Mapped[int] = mapped_column(ForeignKey("quiz_attempts.id", ondelete="CASCADE"), nullable=False)
    question_id: Mapped[int] = mapped_column(ForeignKey("questions.id", ondelete="CASCADE"), nullable=False)
    selected_option_id: Mapped[int] = mapped_column(ForeignKey("answer_options.id", ondelete="CASCADE"), nullable=False)

    attempt: Mapped["QuizAttempt"] = relationship("QuizAttempt", back_populates="user_answers", lazy="selectin")

    def __repr__(self) -> str:
        return f"UserAnswer(id={self.id}, attempt_id={self.attempt_id}, question_id={self.question_id})"
