from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
import logging

from app.database import engine, Base
from app.routes import router

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Создаём таблицы
try:
    Base.metadata.create_all(bind=engine)
    logger.info("База данных инициализирована")
except Exception as e:
    logger.error(f"Ошибка инициализации БД: {e}")

app = FastAPI(
    title="Сириус.Аренда",
    description="Сервис бронирования пространств",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Обработчики ошибок
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    errors = []
    for error in exc.errors():
        errors.append({
            "field": ".".join(str(loc) for loc in error["loc"]),
            "message": error["msg"]
        })
    return JSONResponse(
        status_code=400,
        content={"detail": "Ошибка валидации", "errors": errors}
    )

@app.exception_handler(IntegrityError)
async def integrity_error_handler(request, exc):
    logger.error(f"IntegrityError: {exc}")
    return JSONResponse(
        status_code=409,
        content={"detail": "Конфликт данных. Проверьте целостность данных."}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    logger.error(f"Необработанная ошибка: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Внутренняя ошибка сервера"}
    )

# Подключаем роуты
app.include_router(router)

@app.get("/")
def root():
    return {
        "message": "Сириус.Аренда API",
        "docs": "/api/docs",
        "health": "/health"
    }

@app.get("/health")
def health():
    return {"status": "ok"}