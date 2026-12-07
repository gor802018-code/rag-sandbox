from sqlalchemy import Column, Integer, Text, Float, String
from sqlalchemy.orm import declarative_base
from pgvector.sqlalchemy import Vector

# Базовый класс для всех моделей
Base = declarative_base()
# Переводчик Python-объектами и таблицами в Postgres
# Чтобы он знал, какие твои классы являются таблицами, ты создаешь базовый класс Base


class ApartmentVector(Base):
    """
    Таблица, где будут храниться квартиры и их векторы
    """

    __tablename__ = "apartment_vector"

    id = Column(Integer, primary_key=True)

    # 1. Неструктурированные данные (для векторного поиска)
    description = Column(Text, nullable=False)
    embedding = Column(Vector(384))  # размерность e5-small

    # 2. Структурированные данные (для SQL-фильтрации)
    price = Column(Integer, nullable=True)  # Цена в рублях
    rooms = Column(Integer, nullable=True)  # Количество комнат
    area = Column(Float, nullable=True)  # Площадь в кв.м.
    floor = Column(Integer, nullable=True)  # Этаж
    district = Column(String, nullable=True)  # Район (например, "Арбат")

    # 3. Метаданные (для дедупликации и связи с источником)
    source_url = Column(
        String, unique=True, nullable=True
    )  # Чтобы не парсить одно и то же дважды
