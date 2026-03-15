from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Float, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.modules.user.model import User
    from app.modules.quiz.model import Quiz
    from app.modules.user_answer.model import UserAnswer


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    quiz_id: Mapped[int] = mapped_column(ForeignKey("quizzes.id", ondelete="CASCADE"), nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now())
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    score: Mapped[float | None] = mapped_column(Float, nullable=True)

    user: Mapped["User"] = relationship("User", back_populates="quiz_attempts", lazy="selectin")
    quiz: Mapped["Quiz"] = relationship("Quiz", back_populates="quiz_attempts", lazy="selectin")
    user_answers: Mapped[list["UserAnswer"]] = relationship(
        "UserAnswer", back_populates="attempt", lazy="selectin", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"QuizAttempt(id={self.id}, user_id={self.user_id}, quiz_id={self.quiz_id}, score={self.score})"
