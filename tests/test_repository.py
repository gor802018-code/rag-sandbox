import pytest
from src.repositories.apartament import ApartmentRepository
from src.schemas.aprtament import ApartmentRequest
from src.services.embedding import Embedding as EmbeddingService


def test_create_and_find(db_session): # db_session берется из conftest.py
    repo = ApartmentRepository(db_session)
    embed = EmbeddingService()

    # 1. Создаем
    data = ApartmentRequest(description='Светлая студия с ремонтом')
    vector = embed.encode_passage(data.description)
    apt = repo.create(data, vector)

    # 2. Проверяем, что id присвоился
    assert apt.id is not None

    # 3. Ищем
    query_vec = embed.encode_passage('Хочу студию')
    results = repo.find_similar(query_vec)

    # 4. Проверяем что что-то нашли
    assert len(results) > 0
    # Проверяем что сходство в пределах -1 до 1
    assert -1.0 <= results[0][1] <= 1.0
