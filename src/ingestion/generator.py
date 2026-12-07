import random
from src.services.embedding_service import Embedding as EmbeddingService
from src.repositories.apartment import ApartmentRepository
from src.database import SessionLocal
from src.schemas.apartment import ApartmentRequest
from src.core.config import settings

# Шаблоны для генерации
DISTRICTS = [
    "Арбат",
    "Сокол",
    "Пресня",
    "Хамовники",
    "Чертаново",
    "Бутово",
    "Кузьминки",
]
METRO = ["5 минут от метро", "15 минут пешком", "рядом с МЦК", "на машине 10 минут"]
TYPES = ["Студия", "Однокомнатная", "Двухкомнатная", "Трехкомнатная"]
REPAIRS = [
    "Светлый ремонт",
    "Дизайнерский ремонт",
    "Требует косметического ремонта",
    "Бабушкин ремонт",
]
EXTRAS = ["с балконом", "с видом на парк", "с собакой можно", "с мебелью", "пустая"]


def generate_description() -> str:
    district = random.choice(DISTRICTS)
    metro = random.choice(METRO)
    apt_type = random.choice(TYPES)
    repair = random.choice(REPAIRS)
    extra = random.choice(EXTRAS)
    area = random.randint(25, 120)
    price = random.randint(30000, 250000)

    return f"{apt_type} {area} кв.м. в районе {district}. {metro}. {repair}. {extra}. Цена: {price} руб."


def main():
    db = SessionLocal()
    repo = ApartmentRepository(db)
    embedder = EmbeddingService(model_name=settings.EMBEDDING.MODEL_NAME)

    print("Генерация 200 квартир...")
    for i in range(200):
        desc = generate_description()
        vector = embedder.encode_passage(desc)
        data = ApartmentRequest(description=desc)
        repo.create(data, vector)

    print("Готово! В базу загружено 200 квартир.")
    db.close()


if __name__ == "__main__":
    main()
