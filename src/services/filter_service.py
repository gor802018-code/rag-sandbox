from typing import List, Tuple
from src.models.apartment import ApartmentVector
import logging

logger = logging.getLogger(__name__)


class ResultFilter:
    """Класс для фильтрации и обработки результатов поиска."""

    @staticmethod
    def filter_by_score(
        results: List[Tuple[ApartmentVector, float]], min_score: float = 0.7
    ) -> List[Tuple[ApartmentVector, float]]:
        """
        Оставляет только те результаты, у которых score >= min_score.
        """
        if not results:
            return []

        filtered = [(apt, score) for apt, score in results if score >= min_score]

        # Логируем, что отсеяли (для отладки)
        if len(filtered) < len(results):
            logger.info(
                f"Фильтр отсеял {len(results) - len(filtered)} нерелевантных результатов"
            )

        return filtered
