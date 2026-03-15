from typing import List, Optional
import logging
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
from sqlalchemy.orm import selectinload

from app.modules.quiz_attempt.crud import get_quiz_attempt_crud
from app.modules.quiz_attempt.model import QuizAttempt
from app.modules.quiz_attempt.schemas import QuizAttemptFinish
from app.modules.user_answer.crud import get_user_answer_crud
from app.modules.user_answer.model import UserAnswer
from app.modules.answer_option.model import AnswerOption
from app.modules.question.crud import get_question_crud

logger = logging.getLogger(__name__)


class QuizAttemptService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.quiz_attempt_crud = get_quiz_attempt_crud(db)
        self.user_answer_crud = get_user_answer_crud(db)
        self.question_crud = get_question_crud(db)

    async def start_quiz_attempt(self, user_id: int, quiz_id: int) -> Optional[QuizAttempt]:
        """Начинает новую попытку прохождения теста"""
        # Проверяем, нет ли активной попытки
        existing_attempt = await self.quiz_attempt_crud.get_active_attempt(user_id, quiz_id)
        if existing_attempt:
            return existing_attempt

        # Создаем новую попытку
        from app.modules.quiz_attempt.schemas import QuizAttemptCreate
        attempt_data = QuizAttemptCreate(user_id=user_id, quiz_id=quiz_id)
        return await self.quiz_attempt_crud.create(attempt_data)

    async def submit_answer(self, attempt_id: int, question_id: int, selected_option_id: int) -> Optional[UserAnswer]:
        """Сохраняет ответ пользователя на вопрос"""
        logger.info(f"Submitting answer - attempt: {attempt_id}, question: {question_id}, option: {selected_option_id}")
        
        # Проверяем, существует ли попытка и активна ли она
        attempt = await self.quiz_attempt_crud.get_by_id(attempt_id)
        if not attempt:
            logger.error(f"Attempt {attempt_id} not found")
            return None
            
        if attempt.finished_at:
            logger.warning(f"Attempt {attempt_id} already finished")
            return None

        # Проверяем, не отвечал ли пользователь на этот вопрос ранее
        existing_answer = await self.user_answer_crud.check_answer_exists(attempt_id, question_id)
        if existing_answer:
            logger.info(f"Updating existing answer for question {question_id}")
            # Обновляем существующий ответ
            from app.modules.user_answer.schemas import UserAnswerCreate
            answer_data = UserAnswerCreate(
                attempt_id=attempt_id,
                question_id=question_id,
                selected_option_id=selected_option_id
            )
            # Находим существующий ответ и обновляем его
            answers = await self.user_answer_crud.get_by_attempt_id(attempt_id)
            for answer in answers:
                if answer.question_id == question_id:
                    updated_answer = await self.user_answer_crud.update(answer.id, answer_data)
                    logger.info(f"Answer updated: {updated_answer.id if updated_answer else 'None'}")
                    return updated_answer
        else:
            logger.info(f"Creating new answer for question {question_id}")
            # Создаем новый ответ
            from app.modules.user_answer.schemas import UserAnswerCreate
            answer_data = UserAnswerCreate(
                attempt_id=attempt_id,
                question_id=question_id,
                selected_option_id=selected_option_id
            )
            new_answer = await self.user_answer_crud.create(answer_data)
            logger.info(f"Answer created: {new_answer.id if new_answer else 'None'}")
            return new_answer

    async def finish_quiz_attempt(self, attempt_id: int) -> Optional[dict]:
        """Завершает попытку прохождения теста и рассчитывает оценку"""
        logger.info(f"Finishing attempt {attempt_id}")
        
        # Получаем попытку
        attempt = await self.quiz_attempt_crud.get_by_id(attempt_id)
        if not attempt:
            logger.error(f"Attempt {attempt_id} not found")
            return None
        
        if attempt.finished_at:
            logger.warning(f"Attempt {attempt_id} already finished")
            return None

        logger.info(f"Attempt found, quiz_id: {attempt.quiz_id}")

        # Получаем все ответы пользователя
        user_answers = await self.user_answer_crud.get_user_answers_for_attempt(attempt_id)
        logger.info(f"User answers count: {len(user_answers) if user_answers else 0}")
        
        if not user_answers:
            logger.warning(f"No user answers found for attempt {attempt_id}")
            # Не возвращаем None, а продолжаем с 0 ответов
            user_answers = []

        # Получаем все вопросы теста с вариантами ответов
        questions = await self.question_crud.get_by_quiz_id(attempt.quiz_id)
        total_questions = len(questions)
        logger.info(f"Total questions: {total_questions}")
        
        # Показываем информацию о правильных ответах для отладки
        for question in questions:
            # Получаем все варианты ответов для этого вопроса
            options_result = await self.db.execute(
                select(AnswerOption).where(AnswerOption.question_id == question.id)
            )
            options = options_result.scalars().all()
            
            correct_options = [opt for opt in options if opt.is_correct]
            logger.debug(f"Question {question.id}: {len(correct_options)} correct options out of {len(options)}")
            for opt in correct_options:
                logger.debug(f"Correct option: {opt.id} - {opt.text[:30]}...")

        if total_questions == 0:
            logger.error(f"No questions found for quiz {attempt.quiz_id}")
            return None

        # Подсчитываем правильные ответы
        correct_answers = 0
        answer_details = []

        logger.info(f"Processing {len(user_answers)} user answers...")
        
        for user_answer in user_answers:
            logger.debug(f"Processing answer {user_answer.id}, selected_option: {user_answer.selected_option_id}")
            
            # Получаем выбранный вариант ответа
            result = await self.db.execute(
                select(AnswerOption).where(AnswerOption.id == user_answer.selected_option_id)
            )
            selected_option = result.scalar_one_or_none()
            
            logger.debug(f"Selected option found: {selected_option is not None}")
            if selected_option:
                logger.debug(f"Option text: {selected_option.text[:50]}...")
                logger.debug(f"Option is_correct: {selected_option.is_correct}")

            if selected_option:
                if selected_option.is_correct:
                    correct_answers += 1
                    is_correct = True
                    logger.info(f"Answer {user_answer.id} is CORRECT")
                else:
                    is_correct = False
                    logger.info(f"Answer {user_answer.id} is INCORRECT - option is_correct=False")
            else:
                is_correct = False
                logger.warning(f"Answer {user_answer.id} is INCORRECT - option not found")

            answer_details.append({
                "question_id": user_answer.question_id,
                "selected_option_id": user_answer.selected_option_id,
                "is_correct": is_correct,
                "selected_option_text": selected_option.text if selected_option else "Not found",
                "selected_option_is_correct": selected_option.is_correct if selected_option else False
            })

        # Рассчитываем оценку в процентах
        score_percentage = (correct_answers / total_questions) * 100 if total_questions > 0 else 0
        logger.info(f"Score: {correct_answers}/{total_questions} = {score_percentage}%")

        # Завершаем попытку и сохраняем оценку
        finished_attempt = await self.quiz_attempt_crud.finish_attempt(attempt_id, score_percentage)

        if not finished_attempt:
            logger.error(f"Failed to finish attempt {attempt_id}")
            return None

        result = {
            "attempt_id": attempt_id,
            "user_id": attempt.user_id,
            "quiz_id": attempt.quiz_id,
            "total_questions": total_questions,
            "correct_answers": correct_answers,
            "score_percentage": round(score_percentage, 2),
            "finished_at": finished_attempt.finished_at,
            "message": f"Ваша оценка: {round(score_percentage, 2)}% ({correct_answers} из {total_questions} правильных ответов)",
            "answer_details": answer_details
        }
        
        logger.info(f"Quiz attempt {attempt_id} finished successfully with score {score_percentage}%")
        return result

    async def get_attempt_result(self, attempt_id: int) -> Optional[dict]:
        """Получает результат завершенной попытки"""
        attempt = await self.quiz_attempt_crud.get_by_id(attempt_id)
        if not attempt or not attempt.finished_at:
            return None

        user_answers = await self.user_answer_crud.get_user_answers_for_attempt(attempt_id)
        questions = await self.question_crud.get_by_quiz_id(attempt.quiz_id)
        
        total_questions = len(questions)
        correct_answers = 0
        answer_details = []

        for user_answer in user_answers:
            result = await self.db.execute(
                select(AnswerOption).where(AnswerOption.id == user_answer.selected_option_id)
            )
            selected_option = result.scalar_one_or_none()

            if selected_option and selected_option.is_correct:
                correct_answers += 1
                is_correct = True
            else:
                is_correct = False

            answer_details.append({
                "question_id": user_answer.question_id,
                "selected_option_id": user_answer.selected_option_id,
                "is_correct": is_correct
            })

        return {
            "attempt_id": attempt_id,
            "user_id": attempt.user_id,
            "quiz_id": attempt.quiz_id,
            "total_questions": total_questions,
            "correct_answers": correct_answers,
            "score_percentage": attempt.score,
            "finished_at": attempt.finished_at,
            "message": f"Ваша оценка: {round(attempt.score, 2)}% ({correct_answers} из {total_questions} правильных ответов)",
            "answer_details": answer_details
        }

    async def get_user_attempts(self, user_id: int, quiz_id: Optional[int] = None) -> List[dict]:
        """Получает все попытки пользователя"""
        if quiz_id:
            attempts = await self.quiz_attempt_crud.get_by_quiz_id(quiz_id)
            attempts = [a for a in attempts if a.user_id == user_id]
        else:
            attempts = await self.quiz_attempt_crud.get_by_user_id(user_id)

        results = []
        for attempt in attempts:
            result_data = {
                "attempt_id": attempt.id,
                "quiz_id": attempt.quiz_id,
                "started_at": attempt.started_at,
                "finished_at": attempt.finished_at,
                "score": attempt.score,
                "is_completed": attempt.finished_at is not None
            }
            results.append(result_data)

        return results


def get_quiz_attempt_service(db: AsyncSession) -> QuizAttemptService:
    return QuizAttemptService(db)