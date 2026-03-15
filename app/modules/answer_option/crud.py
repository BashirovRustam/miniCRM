from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload

from .model import AnswerOption
from .schemas import AnswerOptionCreate, AnswerOptionUpdate


class AnswerOptionCRUD:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, option_data: AnswerOptionCreate) -> AnswerOption:
        db_option = AnswerOption(
            text=option_data.text,
            is_correct=option_data.is_correct,
            question_id=option_data.question_id,
        )
        self.db.add(db_option)
        await self.db.commit()
        await self.db.refresh(db_option)
        return db_option

    async def get_by_id(self, option_id: int) -> Optional[AnswerOption]:
        result = await self.db.execute(
            select(AnswerOption)
            .options(selectinload(AnswerOption.question))
            .where(AnswerOption.id == option_id)
        )
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[AnswerOption]:
        result = await self.db.execute(
            select(AnswerOption)
            .options(selectinload(AnswerOption.question))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_question_id(self, question_id: int, skip: int = 0, limit: int = 100) -> List[AnswerOption]:
        result = await self.db.execute(
            select(AnswerOption)
            .options(selectinload(AnswerOption.question))
            .where(AnswerOption.question_id == question_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_correct_option(self, question_id: int) -> Optional[AnswerOption]:
        result = await self.db.execute(
            select(AnswerOption)
            .options(selectinload(AnswerOption.question))
            .where(and_(AnswerOption.question_id == question_id, AnswerOption.is_correct == True))
        )
        return result.scalar_one_or_none()

    async def update(self, option_id: int, option_data: AnswerOptionUpdate) -> Optional[AnswerOption]:
        result = await self.db.execute(select(AnswerOption).where(AnswerOption.id == option_id))
        db_option = result.scalar_one_or_none()
        
        if not db_option:
            return None
            
        update_data = option_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_option, field, value)
            
        await self.db.commit()
        await self.db.refresh(db_option)
        return db_option

    async def delete(self, option_id: int) -> bool:
        result = await self.db.execute(select(AnswerOption).where(AnswerOption.id == option_id))
        db_option = result.scalar_one_or_none()
        
        if not db_option:
            return False
            
        await self.db.delete(db_option)
        await self.db.commit()
        return True

    async def set_correct_option(self, question_id: int, option_id: int) -> Optional[AnswerOption]:
        # First, unset all correct options for this question
        await self.db.execute(
            select(AnswerOption).where(AnswerOption.question_id == question_id)
        ).scalars().all()
        
        result = await self.db.execute(
            select(AnswerOption).where(AnswerOption.question_id == question_id)
        )
        options = result.scalars().all()
        
        for option in options:
            option.is_correct = False
        
        # Set the new correct option
        result = await self.db.execute(select(AnswerOption).where(AnswerOption.id == option_id))
        db_option = result.scalar_one_or_none()
        
        if not db_option or db_option.question_id != question_id:
            return None
            
        db_option.is_correct = True
        await self.db.commit()
        await self.db.refresh(db_option)
        return db_option

    async def search_by_text(self, text: str, skip: int = 0, limit: int = 100) -> List[AnswerOption]:
        result = await self.db.execute(
            select(AnswerOption)
            .options(selectinload(AnswerOption.question))
            .where(AnswerOption.text.ilike(f"%{text}%"))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()


def get_answer_option_crud(db: AsyncSession) -> AnswerOptionCRUD:
    return AnswerOptionCRUD(db)
