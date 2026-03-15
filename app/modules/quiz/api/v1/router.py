from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import get_session
from app.modules.quiz.crud import get_quiz_crud
from app.modules.quiz.schemas import QuizRead, QuizWithQuestions

router = APIRouter()


@router.get("/", response_model=List[QuizRead])
async def get_quizzes(
    skip: int = 0,
    limit: int = 100,
    active_only: bool = False,
    db: AsyncSession = Depends(get_session)
):
    crud = get_quiz_crud(db)
    if active_only:
        quizzes = await crud.get_active_quizzes(skip=skip, limit=limit)
    else:
        quizzes = await crud.get_all(skip=skip, limit=limit)
    return quizzes


@router.get("/{quiz_id}/with-questions", response_model=QuizWithQuestions)
async def get_quiz_with_questions(
    quiz_id: int,
    db: AsyncSession = Depends(get_session)
):
    crud = get_quiz_crud(db)
    quiz = await crud.get_with_questions(quiz_id)
    return quiz


@router.get("/{quiz_id}", response_model=QuizRead)
async def get_quiz(
    quiz_id: int,
    db: AsyncSession = Depends(get_session)
):
    crud = get_quiz_crud(db)
    quiz = await crud.get_by_id(quiz_id)
    return quiz
