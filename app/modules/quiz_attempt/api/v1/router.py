from typing import List
import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import get_session
from app.modules.quiz_attempt.crud import get_quiz_attempt_crud
from app.modules.quiz_attempt.schemas import (
    QuizAttemptRead, 
    QuizAttemptStart, 
    QuizAttemptStartResponse,
    QuizAttemptFinishResponse
)
from app.services.quiz_attempt_services import get_quiz_attempt_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/", response_model=List[QuizAttemptRead])
async def get_quiz_attempts(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_session)
):
    crud = get_quiz_attempt_crud(db)
    attempts = await crud.get_all(skip=skip, limit=limit)
    return attempts


@router.post("/", response_model=QuizAttemptStartResponse)
async def create_quiz_attempt(
    quiz_data: QuizAttemptStart,
    user_id: int,  # В реальном приложении это будет получаться из JWT токена
    db: AsyncSession = Depends(get_session)
):
    """Создает новую попытку прохождения теста (альтернативный эндпоинт)"""
    service = get_quiz_attempt_service(db)
    attempt = await service.start_quiz_attempt(user_id, quiz_data.quiz_id)
    
    if not attempt:
        raise HTTPException(status_code=400, detail="Не удалось начать попытку")
    
    return {
        "attempt_id": attempt.id,
        "message": "Тест начат. Ответьте на вопросы и нажмите 'Пройти тест' для завершения",
        "quiz_id": attempt.quiz_id,
        "started_at": attempt.started_at
    }


@router.get("/{attempt_id}", response_model=QuizAttemptRead)
async def get_quiz_attempt(
    attempt_id: int,
    db: AsyncSession = Depends(get_session)
):
    crud = get_quiz_attempt_crud(db)
    attempt = await crud.get_by_id(attempt_id)
    return attempt


@router.post("/start", response_model=QuizAttemptStartResponse)
async def start_quiz_attempt(
    quiz_data: QuizAttemptStart,
    user_id: int,  # В реальном приложении это будет получаться из JWT токена
    db: AsyncSession = Depends(get_session)
):
    """Начинает новую попытку прохождения теста"""
    service = get_quiz_attempt_service(db)
    attempt = await service.start_quiz_attempt(user_id, quiz_data.quiz_id)
    
    if not attempt:
        raise HTTPException(status_code=400, detail="Не удалось начать попытку")
    
    return {
        "attempt_id": attempt.id,
        "message": "Тест начат. Ответьте на вопросы и нажмите 'Пройти тест' для завершения",
        "quiz_id": attempt.quiz_id,
        "started_at": attempt.started_at
    }


@router.post("/{attempt_id}/submit-answer")
async def submit_answer(
    attempt_id: int,
    question_id: int,
    selected_option_id: int,
    db: AsyncSession = Depends(get_session)
):
    """Сохраняет ответ пользователя на вопрос"""
    service = get_quiz_attempt_service(db)
    answer = await service.submit_answer(attempt_id, question_id, selected_option_id)
    
    if not answer:
        raise HTTPException(status_code=400, detail="Не удалось сохранить ответ")
    
    return {"message": "Ответ сохранен"}


@router.post("/{attempt_id}/finish", response_model=QuizAttemptFinishResponse)
async def finish_quiz_attempt(
    attempt_id: int,
    db: AsyncSession = Depends(get_session)
):
    """Завершает тест и рассчитывает оценку"""
    logger.info(f"Router finishing attempt {attempt_id}")
    
    try:
        service = get_quiz_attempt_service(db)
        result = await service.finish_quiz_attempt(attempt_id)
        
        if not result:
            logger.error(f"Service returned None for attempt {attempt_id}")
            raise HTTPException(status_code=400, detail="Не удалось завершить тест - сервис вернул None")
        
        logger.info(f"Router returning result for attempt {attempt_id}")
        return result
        
    except Exception as e:
        logger.error(f"Exception in finish_quiz_attempt: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Ошибка при завершении теста: {str(e)}")


@router.get("/{attempt_id}/result")
async def get_attempt_result(
    attempt_id: int,
    db: AsyncSession = Depends(get_session)
):
    """Получает результат завершенного теста"""
    service = get_quiz_attempt_service(db)
    result = await service.get_attempt_result(attempt_id)
    
    if not result:
        raise HTTPException(status_code=404, detail="Результат не найден")
    
    return result


@router.get("/user/{user_id}")
async def get_user_attempts(
    user_id: int,
    quiz_id: int = None,
    db: AsyncSession = Depends(get_session)
):
    """Получает все попытки пользователя"""
    service = get_quiz_attempt_service(db)
    attempts = await service.get_user_attempts(user_id, quiz_id)
    return attempts
