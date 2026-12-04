import logging
from typing import List, Any
from avito_sdk import AvitoClient
from src.core.config import settings

logger = logging.getLogger(__name__)


class AvitoParser:
    """
    Обертка над avito-sdk.
    Изолирует логику парсинга от остального проекта.
    """

    def __init__(self):
        # Инициализируем клиент (пока без прокси)
        self.client = AvitoClient()

    def search(
        self,
        query: str,
        region: str = settings.PARSER.REGION,
        limit: int = settings.PARSER.LIMIT,
    ) -> List[Any]:
        """
        Ищет объявления на Авито.
        Возвращает список сырых объектов (Item).
        """
        logger.info(f"AvitoParser: начало поиска '{query}' (лимит: {limit})")

        try:
            # Запускаем поиск. Обрати внимание: avito-sdk может не поддерживать limit напрямую,
            # тогда он вернет первую страницу (обычно это 50 объявлений).
            # Мы просто обрежем результат вручную.
            results = self.client.search(query=query, region=region)

            # Обрезаем до нужного лимита
            results = results[:limit]

            logger.info(f"AvitoParser: найдено {len(results)} объявлений")
            return results

        except Exception as e:
            logger.error(f"AvitoParser: ошибка парсинга - {e}")
            return []
