from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import get_session
from app.modules.user_answer.crud import get_user_answer_crud
from app.modules.user_answer.schemas import UserAnswerRead

router = APIRouter()


@router.get("/", response_model=List[UserAnswerRead])
async def get_user_answers(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_session)
):
    crud = get_user_answer_crud(db)
    answers = await crud.get_all(skip=skip, limit=limit)
    return answers


@router.get("/{answer_id}", response_model=UserAnswerRead)
async def get_user_answer(
    answer_id: int,
    db: AsyncSession = Depends(get_session)
):
    crud = get_user_answer_crud(db)
    answer = await crud.get_by_id(answer_id)
    return answer
