from sqlalchemy.orm import Session
from typing import List, Tuple
from sqlalchemy import select

from src.models.apartement import ApartmentVector
from src.schemas.aprtament import ApartmentRequest

class ApartmentRepository:
    def __init__(self, db_session: Session):
        self.db_session = db_session
        # Подключение к БД

    def create(self, data:ApartmentRequest, embedding:List[float]) -> None:
        apartment = ApartmentVector(
            description=data.description,
            embedding=embedding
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


    def find_similar(self, query_embedding:List[float], limit:int = 5)-> List[Tuple[ApartmentVector, float]]:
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























