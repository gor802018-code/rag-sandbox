from typing import List, Tuple
from sqlalchemy.orm import Session
import logging

from src.services.query_parser_service import QueryParser
from src.repositories.apartment import ApartmentRepository
from src.services.embedding_service import Embedding as EmbeddingService
from src.models.apartment import ApartmentVector
from src.core.exceptions import EmptyQueryError, NoFiltersFoundError
from src.core.messages import ERROR_EMPTY_QUERY

logger = logging.getLogger(__name__)


class SearchService:
    """Оркестрирует поиск: превращает текст в вектор и достает похожие квартиры из БД."""

    def __init__(self, db: Session):
        self.db = db
        self.repo = ApartmentRepository(db)
        self.embedder = EmbeddingService()
        self.parser = QueryParser()

    def search(self, query: str, limit: int = 5) -> List[Tuple[ApartmentVector, float]]:
        """
        Гибридный поиск:
        1. Парсим фильтры (DSE).
        2. Если есть фильтры — идем в SQL.
        3. Если нет (или SQL пуст) — идем в векторный поиск.
        """

        if not query or not query.strip():
            raise EmptyQueryError(ERROR_EMPTY_QUERY)

        # 1. Парсим запрос (DSE)
        extracted = self.parser.parse(query)

        logger.info(
            f"Поиск по: '{extracted.semantic_query}' | Фильтры: {extracted.filters}"
        )

        sql_results = []
        try:
            if (
                extracted.rooms is not None
                or extracted.max_price is not None
                or extracted.filters
            ):
                sql_results = self.repo.find_by_dynamic_filters(extracted, limit=limit)
                logger.info(f"SQL нашел {len(sql_results)} квартир")
        except NoFiltersFoundError:
            # Если фильтров нет (или они не подошли), просто идем дальше
            logger.info("SQL-фильтров нет, переключаемся на векторы")
            sql_results = []

            # 3. Если SQL что-то нашел — возвращаем это (приоритет точности)
        if sql_results:
            # Оборачиваем в кортеж (объект, 1.0), чтобы соответствовать типу ответа
            return [(apt, 1.0) for apt in sql_results]

        # Если SQL ничего не нашел (или фильтров не было) — идем в векторный поиск

        # ВАЖНО: используем encode_query с префиксом 'query:',
        # иначе качество поиска упадет (модель E5 требует этого).
        # 2. Делаем вектор из очищенного текста
        query_vector = self.embedder.encode_query(extracted.semantic_query)

        # Возвращаем то, что нашел репозиторий (он уже отсортировал по расстоянию)
        results = self.repo.find_similar(query_vector, limit=limit)
        logger.info(f"Векторный поиск нашел {len(results)} квартир")
        return results
