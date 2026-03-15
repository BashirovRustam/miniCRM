from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
from sqlalchemy.orm import selectinload

from .model import UserAnswer
from .schemas import UserAnswerCreate, UserAnswerBatch


class UserAnswerCRUD:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, answer_data: UserAnswerCreate) -> UserAnswer:
        db_answer = UserAnswer(
            attempt_id=answer_data.attempt_id,
            question_id=answer_data.question_id,
            selected_option_id=answer_data.selected_option_id,
        )
        self.db.add(db_answer)
        await self.db.commit()
        await self.db.refresh(db_answer)
        return db_answer

    async def create_batch(self, answers_batch: UserAnswerBatch) -> List[UserAnswer]:
        db_answers = []
        for answer_data in answers_batch.answers:
            db_answer = UserAnswer(
                attempt_id=answer_data.attempt_id,
                question_id=answer_data.question_id,
                selected_option_id=answer_data.selected_option_id,
            )
            db_answers.append(db_answer)
        
        self.db.add_all(db_answers)
        await self.db.commit()
        
        for answer in db_answers:
            await self.db.refresh(answer)
            
        return db_answers

    async def get_by_id(self, answer_id: int) -> Optional[UserAnswer]:
        result = await self.db.execute(
            select(UserAnswer)
            .options(selectinload(UserAnswer.attempt))
            .where(UserAnswer.id == answer_id)
        )
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[UserAnswer]:
        result = await self.db.execute(
            select(UserAnswer)
            .options(selectinload(UserAnswer.attempt))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_attempt_id(self, attempt_id: int, skip: int = 0, limit: int = 100) -> List[UserAnswer]:
        result = await self.db.execute(
            select(UserAnswer)
            .options(selectinload(UserAnswer.attempt))
            .where(UserAnswer.attempt_id == attempt_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_question_id(self, question_id: int, skip: int = 0, limit: int = 100) -> List[UserAnswer]:
        result = await self.db.execute(
            select(UserAnswer)
            .options(selectinload(UserAnswer.attempt))
            .where(UserAnswer.question_id == question_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_user_answers_for_attempt(self, attempt_id: int) -> List[UserAnswer]:
        result = await self.db.execute(
            select(UserAnswer)
            .options(selectinload(UserAnswer.attempt))
            .where(UserAnswer.attempt_id == attempt_id)
        )
        return result.scalars().all()

    async def check_answer_exists(self, attempt_id: int, question_id: int) -> bool:
        result = await self.db.execute(
            select(UserAnswer)
            .where(and_(UserAnswer.attempt_id == attempt_id, UserAnswer.question_id == question_id))
        )
        return result.scalar_one_or_none() is not None

    async def update(self, answer_id: int, answer_data: UserAnswerCreate) -> Optional[UserAnswer]:
        result = await self.db.execute(select(UserAnswer).where(UserAnswer.id == answer_id))
        db_answer = result.scalar_one_or_none()
        
        if not db_answer:
            return None
            
        db_answer.attempt_id = answer_data.attempt_id
        db_answer.question_id = answer_data.question_id
        db_answer.selected_option_id = answer_data.selected_option_id
            
        await self.db.commit()
        await self.db.refresh(db_answer)
        return db_answer

    async def delete(self, answer_id: int) -> bool:
        result = await self.db.execute(select(UserAnswer).where(UserAnswer.id == answer_id))
        db_answer = result.scalar_one_or_none()
        
        if not db_answer:
            return False
            
        await self.db.delete(db_answer)
        await self.db.commit()
        return True

    async def delete_by_attempt_id(self, attempt_id: int) -> int:
        result = await self.db.execute(
            select(UserAnswer).where(UserAnswer.attempt_id == attempt_id)
        )
        answers = result.scalars().all()
        
        count = len(answers)
        for answer in answers:
            await self.db.delete(answer)
            
        await self.db.commit()
        return count

    async def get_attempt_statistics(self, attempt_id: int) -> Optional[dict]:
        result = await self.db.execute(
            select(func.count(UserAnswer.id))
            .where(UserAnswer.attempt_id == attempt_id)
        )
        total_answers = result.scalar()
        
        return {
            "total_answers": total_answers,
            "attempt_id": attempt_id
        }

    async def get_question_statistics(self, question_id: int) -> Optional[dict]:
        result = await self.db.execute(
            select(
                func.count(UserAnswer.id),
                func.count(func.distinct(UserAnswer.selected_option_id))
            )
            .where(UserAnswer.question_id == question_id)
        )
        total_answers, unique_options = result.first()
        
        return {
            "total_answers": total_answers,
            "unique_options_chosen": unique_options
        }


def get_user_answer_crud(db: AsyncSession) -> UserAnswerCRUD:
    return UserAnswerCRUD(db)
