from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from .model import Quiz
from ..question.model import Question
from ..answer_option.model import AnswerOption
from .schemas import QuizCreate, QuizUpdate


class QuizCRUD:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, quiz_data: QuizCreate) -> Quiz:
        db_quiz = Quiz(
            title=quiz_data.title,
            description=quiz_data.description,
        )
        self.db.add(db_quiz)
        await self.db.commit()
        await self.db.refresh(db_quiz)
        return db_quiz

    async def get_by_id(self, quiz_id: int) -> Optional[Quiz]:
        result = await self.db.execute(
            select(Quiz)
            .options(
                selectinload(Quiz.questions),
                selectinload(Quiz.quiz_attempts)
            )
            .where(Quiz.id == quiz_id)
        )
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100, active_only: bool = False) -> List[Quiz]:
        query = select(Quiz).options(
            selectinload(Quiz.questions),
            selectinload(Quiz.quiz_attempts)
        )
        
        if active_only:
            query = query.where(Quiz.is_active == True)
            
        query = query.offset(skip).limit(limit)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_active_quizzes(self, skip: int = 0, limit: int = 100) -> List[Quiz]:
        result = await self.db.execute(
            select(Quiz)
            .options(
                selectinload(Quiz.questions),
                selectinload(Quiz.quiz_attempts)
            )
            .where(Quiz.is_active == True)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def update(self, quiz_id: int, quiz_data: QuizUpdate) -> Optional[Quiz]:
        result = await self.db.execute(select(Quiz).where(Quiz.id == quiz_id))
        db_quiz = result.scalar_one_or_none()
        
        if not db_quiz:
            return None
            
        update_data = quiz_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_quiz, field, value)
            
        await self.db.commit()
        await self.db.refresh(db_quiz)
        return db_quiz

    async def delete(self, quiz_id: int) -> bool:
        result = await self.db.execute(select(Quiz).where(Quiz.id == quiz_id))
        db_quiz = result.scalar_one_or_none()
        
        if not db_quiz:
            return False
            
        await self.db.delete(db_quiz)
        await self.db.commit()
        return True

    async def search_by_title(self, title: str, skip: int = 0, limit: int = 100) -> List[Quiz]:
        result = await self.db.execute(
            select(Quiz)
            .options(
                selectinload(Quiz.questions),
                selectinload(Quiz.quiz_attempts)
            )
            .where(Quiz.title.ilike(f"%{title}%"))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_with_questions(self, quiz_id: int) -> Optional[Quiz]:
        result = await self.db.execute(
            select(Quiz)
            .options(selectinload(Quiz.questions).selectinload(Question.answer_options))
            .where(Quiz.id == quiz_id)
        )
        return result.scalar_one_or_none()


def get_quiz_crud(db: AsyncSession) -> QuizCRUD:
    return QuizCRUD(db)
