from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import get_session
from app.modules.question.crud import get_question_crud
from app.modules.question.schemas import QuestionRead

router = APIRouter()


@router.get("/", response_model=List[QuestionRead])
async def get_questions(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_session)
):
    crud = get_question_crud(db)
    questions = await crud.get_all(skip=skip, limit=limit)
    return questions


@router.get("/{question_id}", response_model=QuestionRead)
async def get_question(
    question_id: int,
    db: AsyncSession = Depends(get_session)
):
    crud = get_question_crud(db)
    question = await crud.get_by_id(question_id)
    return question
