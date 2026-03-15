from datetime import datetime
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
from sqlalchemy.orm import selectinload

from .model import QuizAttempt
from .schemas import QuizAttemptCreate, QuizAttemptUpdate


class QuizAttemptCRUD:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, attempt_data: QuizAttemptCreate) -> QuizAttempt:
        db_attempt = QuizAttempt(
            user_id=attempt_data.user_id,
            quiz_id=attempt_data.quiz_id,
            started_at=datetime.now(),
        )
        self.db.add(db_attempt)
        await self.db.commit()
        await self.db.refresh(db_attempt)
        return db_attempt

    async def get_by_id(self, attempt_id: int) -> Optional[QuizAttempt]:
        result = await self.db.execute(
            select(QuizAttempt)
            .options(
                selectinload(QuizAttempt.user),
                selectinload(QuizAttempt.quiz),
                selectinload(QuizAttempt.user_answers)
            )
            .where(QuizAttempt.id == attempt_id)
        )
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[QuizAttempt]:
        result = await self.db.execute(
            select(QuizAttempt)
            .options(
                selectinload(QuizAttempt.user),
                selectinload(QuizAttempt.quiz),
                selectinload(QuizAttempt.user_answers)
            )
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_user_id(self, user_id: int, skip: int = 0, limit: int = 100) -> List[QuizAttempt]:
        result = await self.db.execute(
            select(QuizAttempt)
            .options(
                selectinload(QuizAttempt.user),
                selectinload(QuizAttempt.quiz),
                selectinload(QuizAttempt.user_answers)
            )
            .where(QuizAttempt.user_id == user_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_quiz_id(self, quiz_id: int, skip: int = 0, limit: int = 100) -> List[QuizAttempt]:
        result = await self.db.execute(
            select(QuizAttempt)
            .options(
                selectinload(QuizAttempt.user),
                selectinload(QuizAttempt.quiz),
                selectinload(QuizAttempt.user_answers)
            )
            .where(QuizAttempt.quiz_id == quiz_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_active_attempt(self, user_id: int, quiz_id: int) -> Optional[QuizAttempt]:
        result = await self.db.execute(
            select(QuizAttempt)
            .options(
                selectinload(QuizAttempt.user),
                selectinload(QuizAttempt.quiz),
                selectinload(QuizAttempt.user_answers)
            )
            .where(
                and_(
                    QuizAttempt.user_id == user_id,
                    QuizAttempt.quiz_id == quiz_id,
                    QuizAttempt.finished_at.is_(None)
                )
            )
        )
        return result.scalar_one_or_none()

    async def update(self, attempt_id: int, attempt_data: QuizAttemptUpdate) -> Optional[QuizAttempt]:
        result = await self.db.execute(select(QuizAttempt).where(QuizAttempt.id == attempt_id))
        db_attempt = result.scalar_one_or_none()
        
        if not db_attempt:
            return None
            
        update_data = attempt_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_attempt, field, value)
            
        await self.db.commit()
        await self.db.refresh(db_attempt)
        return db_attempt

    async def finish_attempt(self, attempt_id: int, score: float) -> Optional[QuizAttempt]:
        result = await self.db.execute(select(QuizAttempt).where(QuizAttempt.id == attempt_id))
        db_attempt = result.scalar_one_or_none()
        
        if not db_attempt:
            return None
            
        db_attempt.finished_at = datetime.now()
        db_attempt.score = score
        
        await self.db.commit()
        await self.db.refresh(db_attempt)
        return db_attempt

    async def delete(self, attempt_id: int) -> bool:
        result = await self.db.execute(select(QuizAttempt).where(QuizAttempt.id == attempt_id))
        db_attempt = result.scalar_one_or_none()
        
        if not db_attempt:
            return False
            
        await self.db.delete(db_attempt)
        await self.db.commit()
        return True

    async def get_user_quiz_statistics(self, user_id: int, quiz_id: int) -> Optional[dict]:
        result = await self.db.execute(
            select(func.count(QuizAttempt.id), func.avg(QuizAttempt.score))
            .where(and_(QuizAttempt.user_id == user_id, QuizAttempt.quiz_id == quiz_id))
        )
        count, avg_score = result.first()
        
        if count == 0:
            return None
            
        return {
            "total_attempts": count,
            "average_score": float(avg_score) if avg_score else 0.0
        }

    async def get_quiz_statistics(self, quiz_id: int) -> Optional[dict]:
        result = await self.db.execute(
            select(func.count(QuizAttempt.id), func.avg(QuizAttempt.score))
            .where(and_(QuizAttempt.quiz_id == quiz_id, QuizAttempt.finished_at.isnot(None)))
        )
        count, avg_score = result.first()
        
        if count == 0:
            return None
            
        return {
            "total_completed": count,
            "average_score": float(avg_score) if avg_score else 0.0
        }


def get_quiz_attempt_crud(db: AsyncSession) -> QuizAttemptCRUD:
    return QuizAttemptCRUD(db)
