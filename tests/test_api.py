from fastapi.testclient import TestClient
from src.api.main import app

# Создаем клиент
client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_search_empty_query():
    # Отправляем пустой запрос
    response = client.get("/search?query=")
    # Ожидаем ошибку 400 (или 422, если FastAPI отсеет раньше)
    assert response.status_code in [400, 422]

def test_search_valid_query():
    response = client.get("/search?query=студия")
    assert response.status_code == 200

    data = response.json()
    # Проверяем, что есть поле query
    assert data["query"] == "студия"
    # Проверяем, что есть список results
    assert isinstance(data["results"], list)
    # Если что-то нашли, проверяем структуру первого элемента
    if len(data["results"]) > 0:
        assert "id" in data["results"][0]
        assert "score" in data["results"][0]