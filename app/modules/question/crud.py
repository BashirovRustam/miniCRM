from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from .model import Question
from .schemas import QuestionCreate, QuestionUpdate


class QuestionCRUD:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, question_data: QuestionCreate) -> Question:
        db_question = Question(
            text=question_data.text,
            quiz_id=question_data.quiz_id,
        )
        self.db.add(db_question)
        await self.db.commit()
        await self.db.refresh(db_question)
        return db_question

    async def get_by_id(self, question_id: int) -> Optional[Question]:
        result = await self.db.execute(
            select(Question)
            .options(
                selectinload(Question.quiz),
                selectinload(Question.answer_options)
            )
            .where(Question.id == question_id)
        )
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[Question]:
        result = await self.db.execute(
            select(Question)
            .options(
                selectinload(Question.quiz),
                selectinload(Question.answer_options)
            )
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_quiz_id(self, quiz_id: int, skip: int = 0, limit: int = 100) -> List[Question]:
        result = await self.db.execute(
            select(Question)
            .options(
                selectinload(Question.quiz),
                selectinload(Question.answer_options)
            )
            .where(Question.quiz_id == quiz_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def update(self, question_id: int, question_data: QuestionUpdate) -> Optional[Question]:
        result = await self.db.execute(select(Question).where(Question.id == question_id))
        db_question = result.scalar_one_or_none()
        
        if not db_question:
            return None
            
        update_data = question_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_question, field, value)
            
        await self.db.commit()
        await self.db.refresh(db_question)
        return db_question

    async def delete(self, question_id: int) -> bool:
        result = await self.db.execute(select(Question).where(Question.id == question_id))
        db_question = result.scalar_one_or_none()
        
        if not db_question:
            return False
            
        await self.db.delete(db_question)
        await self.db.commit()
        return True

    async def search_by_text(self, text: str, skip: int = 0, limit: int = 100) -> List[Question]:
        result = await self.db.execute(
            select(Question)
            .options(
                selectinload(Question.quiz),
                selectinload(Question.answer_options)
            )
            .where(Question.text.ilike(f"%{text}%"))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_with_options(self, question_id: int) -> Optional[Question]:
        result = await self.db.execute(
            select(Question)
            .options(selectinload(Question.answer_options))
            .where(Question.id == question_id)
        )
        return result.scalar_one_or_none()


def get_question_crud(db: AsyncSession) -> QuestionCRUD:
    return QuestionCRUD(db)
