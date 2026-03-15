from typing import TYPE_CHECKING

from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.modules.answer_option.model import AnswerOption
    from app.modules.quiz.model import Quiz


class Question(Base):
    __tablename__ = "questions"

    id: Mapped[int] = mapped_column(primary_key=True)
    text: Mapped[str] = mapped_column(String(1000), nullable=False)
    quiz_id: Mapped[int] = mapped_column(ForeignKey("quizzes.id", ondelete="CASCADE"), nullable=False)

    quiz: Mapped["Quiz"] = relationship("Quiz", back_populates="questions", lazy="selectin")
    answer_options: Mapped[list["AnswerOption"]] = relationship(
        "AnswerOption", back_populates="question", lazy="selectin", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"Question(id={self.id}, text={self.text[:50]}..., quiz_id={self.quiz_id})"
