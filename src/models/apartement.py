from sqlalchemy import Column, Integer, Text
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
    description = Column(Text, nullable=False)
    # Здесь хранится сырой текст (без префиксов)
    embedding = Column(Vector(384))
    # Колонка для вектора.  Размерность 384 (как у нашей модели e5-small)
