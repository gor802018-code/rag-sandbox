from src.database import engine
from src.models.apartment import Base


def init_db():
    print("Создаем таблицы в базе данных")
    Base.metadata.create_all(engine)
    # Это команда ищет все классы, унаследованные от Base, и создает для них таблицы

    print("Таблицы созданы")


if __name__ == "__main__":
    init_db()
