import logging
from typing import List, Any
from avito_sdk import AvitoClient
from src.core.config import settings

import json
from pathlib import Path

logger = logging.getLogger(__name__)


class AvitoParser:
    """
    Обертка над avito-sdk.
    Изолирует логику парсинга от остального проекта.
    """

    def __init__(self):
        self.client = AvitoClient()
        # Загружаем список регионов
        regions_path = Path(__file__).parent.parent.parent / "data" / "regions.json"
        with open(regions_path, "r", encoding="utf-8") as f:
            self.valid_regions = json.load(f)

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

        if region not in self.valid_regions:
            raise ValueError(
                f"Неизвестный регион: '{region}'. "
                f"Доступные примеры: {self.valid_regions[1:6]}..."
            )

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
