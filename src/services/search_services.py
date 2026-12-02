from typing import List, Tuple
from sqlalchemy.orm import Session
from src.repositories.apartament import ApartmentRepository
from src.services.embedding import Embedding as EmbeddingService
from src.models.apartement import ApartmentVector
from src.core.exceptions import EmptyQueryError
from src.core.messages import ERROR_EMPTY_QUERY


class SearchService:
    """Оркестрирует поиск: превращает текст в вектор и достает похожие квартиры из БД."""

    def __init__(self, db: Session):
        self.db = db
        self.repo = ApartmentRepository(db)
        self.embedder = EmbeddingService()

    def search(self, query: str, limit: int = 5) -> List[Tuple[ApartmentVector, float]]:
        """
        Ищет квартиры по текстовому запросу.
        Возвращает список кортежей (квартира, score).
        """
        if not query or not query.strip():
            raise EmptyQueryError(ERROR_EMPTY_QUERY)

        # ВАЖНО: используем encode_query с префиксом 'query:',
        # иначе качество поиска упадет (модель E5 требует этого).
        query_vector = self.embedder.encode_query(query)

        # Возвращаем то, что нашел репозиторий (он уже отсортировал по расстоянию)
        return self.repo.find_similar(query_vector, limit=limit)
