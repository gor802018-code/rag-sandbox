from sqlalchemy.orm import Session
from typing import List, Tuple, Any
from sqlalchemy import select
import logging

from src.models.apartment import ApartmentVector
from src.schemas.apartment import ApartmentRequest
from src.schemas.search import ExtractFilter
from src.core.exceptions import NoFiltersFoundError

ALLOWED_COLUMNS = {
    "rooms": ApartmentVector.rooms,
    "max_price": ApartmentVector.price,
    "min_price": ApartmentVector.price,
    "area": ApartmentVector.area,
    "floor": ApartmentVector.floor,
    "district": ApartmentVector.district,
}

logger = logging.getLogger(__name__)


class ApartmentRepository:
    def __init__(self, db_session: Session):
        self.db_session = db_session
        # Подключение к БД

    def create(self, data: ApartmentRequest, embedding: List[float]) -> None:
        apartment = ApartmentVector(
            description=data.description,
            embedding=embedding,
            price=data.price,
            rooms=data.rooms,
            area=data.area,
            floor=data.floor,
            district=data.district,
            source_url=data.source_url,
        )
        # 1. Создаем объект модели (после валидации Pydantic)

        self.db_session.add(apartment)
        # 2. Добавляем в базу

        self.db_session.commit()
        # 3. Сохраняем изменения

        self.db_session.refresh(apartment)
        # 4. Обновляем объект, чтобы получить id из базы

        return apartment
        # Возвращаем объект sqlalchemy, для дальнейших преобразований

    def find_similar(
        self, query_embedding: List[float], limit: int = 5
    ) -> List[Tuple[ApartmentVector, float]]:
        """Ищет похожие квартиры по вектору"""

        distance = ApartmentVector.embedding.cosine_distance(query_embedding)
        # 1. Вычисляем расстояние (cosine_distance) прямо в SQL, косинусное расстояние

        stmt = select(ApartmentVector, distance).order_by(distance).limit(limit)
        # 2. Строим запрос: выбираем квартиру и расстояние, сортируем по расстоянию

        results = self.db_session.execute(stmt).all()
        # 3. Выполняем запрос

        return [(row[0], 1 - row[1]) for row in results]
        # 4. Преобразуем расстояние в сходство (similarity = 1 - distance)

        #  results: [
        #   (ApartmentVector(id=1, ...), 0.3), (объект квартиры, расстояние)
        #   (ApartmentVector(id=2, ...), 0.5)
        # ]

        # row[0] - сам объект квартиры ApartmentVector
        # row[1] - это расстояние (например 0.3), чем меньше расстояние тем лучше

        # Расстояние 0 (идеально) -> Сходство 1 (идеально).
        # Расстояние 2 (полный бред) -> Сходство -1.

    def _prepare_filters(self, extracted: ExtractFilter) -> dict[str, Any]:
        """Собирает все фильтры в один словарь"""
        # Берем необязательные параметры
        filters = extracted.filters.copy()

        # Добавляем обязательные параметры
        # через model_dump(exclude_none=True)
        # Pydantic берет rooms, max_price, district,
        # выкидывает те, что None, и превращает в словарь
        hard_filters = extracted.model_dump(
            exclude_none=True, include={"rooms", "max_price", "district"}
        )

        # Соединяем 2 словаря, получая 1, состоящий из все параметров квартиры
        filters.update(hard_filters)

        return filters

    def find_by_dynamic_filters(self, extracted: ExtractFilter, limit: int = 5):
        filters = self._prepare_filters(extracted)

        if not filters:
            raise NoFiltersFoundError("Нет фильтров для SQL-запросы")

        query = select(ApartmentVector)

        for key, value in filters.items():
            if key not in ALLOWED_COLUMNS:
                logger.warning(f"Поле '{key}' нет в базе, пропускаем")
                continue

            column = ALLOWED_COLUMNS[key]

            if key == "max_price":
                query = query.where(column <= value)
            elif key == "min_price":
                query = query.where(column >= value)
            else:
                query = query.where(column == value)

        logger.info(f"SQL-запрос: {query}")

        return self.db_session.execute(query.limit(limit)).scalars().all()
