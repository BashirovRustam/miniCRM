from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.modules.user.api.v1.router import router as user_router
from app.modules.quiz.api.v1.router import router as quiz_router
from app.modules.question.api.v1.router import router as question_router
from app.modules.answer_option.api.v1.router import router as answer_option_router
from app.modules.quiz_attempt.api.v1.router import router as quiz_attempt_router
from app.modules.user_answer.api.v1.router import router as user_answer_router
from app.core.config import settings

app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# Register all routers
app.include_router(user_router, prefix=f"{settings.API_V1_STR}/users", tags=["users"])
app.include_router(quiz_router, prefix=f"{settings.API_V1_STR}/quizzes", tags=["quizzes"])
app.include_router(question_router, prefix=f"{settings.API_V1_STR}/questions", tags=["questions"])
app.include_router(answer_option_router, prefix=f"{settings.API_V1_STR}/answer-options", tags=["answer-options"])
app.include_router(quiz_attempt_router, prefix=f"{settings.API_V1_STR}/quiz-attempts", tags=["quiz-attempts"])
app.include_router(user_answer_router, prefix=f"{settings.API_V1_STR}/user-answers", tags=["user-answers"])

# Mount static files
app.mount("/static", StaticFiles(directory="templates"), name="static")

@app.get("/")
def read_root():
    return FileResponse("templates/index.html")

@app.get("/quiz")
def serve_quiz():
    return FileResponse("templates/index.html")