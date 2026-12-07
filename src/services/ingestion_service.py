import logging
from src.ingestion.parser import AvitoParser
from src.ingestion.filters import RuleBasedFilter
from src.services.embedding_service import Embedding as EmbeddingService
from src.repositories.apartment import ApartmentRepository
from src.database import SessionLocal

logger = logging.getLogger(__name__)


class IngestionService:
    def __init__(self):
        self.parser = AvitoParser()
        self.rule_filter = RuleBasedFilter()
        # LLM-фильтр включаем только если нужно (чтобы не тормозить)
        self.llm_filter = None
        self.embedder = EmbeddingService()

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

                # 4. Формируем текст (описание)
                title = getattr(item, "title", "")
                price = getattr(item, "price", "")
                text = f"{title}. Цена: {price}"

                # 5. Эмбеддинг
                vector = self.embedder.encode_passage(text)

                # 6. Сохраняем
                repo.create(description=text, embedding=vector)
                saved_count += 1

            except Exception as e:
                logger.error(f"Ошибка при обработке объявления: {e}")
                continue

        db.close()
        logger.info(f"Успешно сохранено: {saved_count} квартир")
