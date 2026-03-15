from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import get_session
from app.modules.answer_option.crud import get_answer_option_crud
from app.modules.answer_option.schemas import AnswerOptionRead

router = APIRouter()


@router.get("/", response_model=List[AnswerOptionRead])
async def get_answer_options(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_session)
):
    crud = get_answer_option_crud(db)
    options = await crud.get_all(skip=skip, limit=limit)
    return options


@router.get("/{option_id}", response_model=AnswerOptionRead)
async def get_answer_option(
    option_id: int,
    db: AsyncSession = Depends(get_session)
):
    crud = get_answer_option_crud(db)
    option = await crud.get_by_id(option_id)
    return option
