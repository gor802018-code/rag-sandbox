import logging
import re

from src.ingestion.parser import AvitoParser
from src.ingestion.filters import RuleBasedFilter
from src.services.embedding_service import Embedding as EmbeddingService
from src.repositories.apartment import ApartmentRepository
from src.database import SessionLocal
from src.schemas.apartment import ApartmentRequest

logger = logging.getLogger(__name__)


class IngestionService:
    def __init__(self):
        self.parser = AvitoParser()
        self.rule_filter = RuleBasedFilter()
        # LLM-фильтр включаем только если нужно (чтобы не тормозить)
        self.llm_filter = None
        self.embedder = EmbeddingService()

    def _parse_title(self, title: str) -> dict[int, int | float, int]:
        """Извлекает rooms area, floor из заголовка (title)"""
        result = {"rooms": None, "area": None, "floor": None}

        # 1. Комнаты
        rooms_match = re.search(r"(\d+)-к\.", title)
        if rooms_match:
            result["rooms"] = int(rooms_match.group(1))
        elif "студия" in title.lower():
            result["rooms"] = 0

        # 2. Площадь
        area_match = re.search(r"(\d+[.,]?\d*)\s*м²", title)
        if area_match:
            area_str = area_match.group(1).replace(",", ".")
            result["area"] = float(area_str)

        # 3. Этаж
        floor_match = re.search(r"(\d+)/(\d+)\s*эт", title)
        if floor_match:
            result["floor"] = int(floor_match.group(1))

        return result

    def run(self, query: str = "квартира", limit: int = 20):
        """Запускает полный цикл: парсинг -> фильтрация -> эмбеддинги -> сохранение"""
        logger.info(f"Запуск парсинга по запросу: {query}")

        # 1. Парсим
        raw_items = self.parser.search(query, limit=limit)
        logger.info(f"Спарсено сырых данных: {len(raw_items)}")

        # 2. Открываем сессию БД
        db = SessionLocal()
        repo = ApartmentRepository(db)

        saved_count = 0
        for item in raw_items:
            try:
                # 3. Фильтруем
                if not self.rule_filter.validate(item):
                    continue

                title = getattr(item, "title", "")
                price_str = getattr(item, "price", "")
                url = getattr(item, "url", "")

                # Парсим структурированные поля из заголовка
                parsed = self._parse_title(title)

                # Парсим цену
                price_digits = re.sub(r"[^\d]", "", str(price_str))
                price = int(price_digits) if price_digits else None

                # Формируем текст для эмбеддинга
                text = f"{title}. Цена: {price_str}"

                # Создаем схему (Pydantic)
                data = ApartmentRequest(
                    description=text,
                    price=price,
                    rooms=parsed["rooms"],
                    area=parsed["area"],
                    floor=parsed["floor"],
                    source_url=url,
                )

                # 6. Эмбеддинг и сохранение
                vector = self.embedder.encode_passage(text)
                repo.create(data, vector)
                saved_count += 1

            except Exception as e:
                logger.error(f"Ошибка при обработке объявления: {e}")
                continue

        db.close()
        logger.info(f"Успешно сохранено: {saved_count} квартир")

        return saved_count
