# Импорты
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from src.api.routes import router  # Роутер
from src.core.exceptions import AppException, EmptyQueryError  # ошибки
from src.core.messages import ERROR_DB_UNAVAILABLE
from sqlalchemy.exc import OperationalError

# 1. Создаем приложение
# Создаем "здание" (приложение). Название будет видно в Swagger.
app = FastAPI(title="RAG Apartment Search API")

# 2. Подключаем роутер (он содержит эндпоинт /search)
# Без этой строчки FastAPI не будет знать о твоем поиске!
# Говорим: "Всё, что написано в routes.py (эндпоинт /search), теперь часть нашего app".
app.include_router(router)

# 3. Глобальные обработчики ошибок (они ловят ошибки из любого места)
# Если в коде вылетит ошибка EmptyQueryError (из-за пустого запроса),
# Охрана перехватит её и вернет клиенту JSON: {"detail": "Запрос пустой"} и код 400.


@app.exception_handler(EmptyQueryError)
async def empty_query_handler(request: Request, exc: EmptyQueryError):
    return JSONResponse(status_code=400, content={"detail": exc.message})


@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(status_code=500, content={"detail": exc.message})


@app.exception_handler(OperationalError)
async def db_connection_error_handler(request: Request, exc: OperationalError):
    # Если упала база, не пугаем пользователя 503-й ошибкой
    return JSONResponse(
        status_code=503,  # Service Unavailable
        content={"detail": ERROR_DB_UNAVAILABLE},
    )


# 4. Простой эндпоинт для проверки, что сервер жив
@app.get("/health")
def health_check():
    return {"status": "ok"}


# uvicorn main:app --reload
# Запуск приложения
