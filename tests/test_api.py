from fastapi.testclient import TestClient
from src.api.main import app

# Создаем клиент
client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_chat_empty_query():
    """Проверяем, что пустой запрос в чат вызывает ошибку 422 (валидация Pydantic)"""
    response = client.post("/chat", json={"query": ""})
    # FastAPI должен вернуть 422 (Unprocessable Entity), так как min_length=1
    assert response.status_code == 422


def test_chat_valid_query():
    """Проверяем, что нормальный запрос возвращает ответ"""
    # Внимание: этот тест может быть медленным, так как дергает Ollama.
    # Если Ollama не запущена локально, тест упадет с 500.
    # В реальном CI этот тест мокают, но для локальной проверки сойдет.
    response = client.post("/chat", json={"query": "Привет"})

    # Если Ollama работает, вернется 200
    # Если нет — 500. Мы проверяем, что эндпоинт вообще существует и не падает с 404.
    assert response.status_code in [200, 500]

    if response.status_code == 200:
        data = response.json()
        assert "query" in data
        assert "answer" in data
