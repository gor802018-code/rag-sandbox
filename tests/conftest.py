import pytest
from sqlalchemy import text
from src.database import SessionLocal
from src.models.apartement import ApartmentVector, Base# Импортируем модели


@pytest.fixture(scope="function")
def db_session():
    # 1. Гарантируем, что таблицы созданы перед тестами
    # (на случай, если база чистая или была перезапущена)
    from src.database import engine
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # 2. Очищаем таблицу безопасно (если она есть)
        # Используем delete() вместо TRUNCATE, он не падает, если таблица пуста
        db.query(ApartmentVector).delete()
        db.commit()
        yield db
    finally:
        db.close()
