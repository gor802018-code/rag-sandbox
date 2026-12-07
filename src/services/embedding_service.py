import logging
from typing import List
from sentence_transformers import SentenceTransformer

# Настраиваем логирование, чтобы видеть, что происходит в консоли
logger = logging.getLogger(__name__)


class Embedding:
    """
    Сервис для превращения текста в векторы.
    """

    def __init__(self, model_name: str = "intfloat/multilingual-e5-small"):
        logger.info(f"Загрузка модели: {model_name}...")
        self.model = SentenceTransformer(model_name)
        self.dimension = self.model.get_sentence_embedding_dimension()
        logger.info(f"Модель загружена. Размерность: {self.dimension}")

    def _encode(self, text: str) -> List[float]:
        """Внутренний метод для генерации вектора"""
        if not text or not isinstance(text, str):
            logger.error("Получен пустой текст или не строка.")
            raise ValueError(
                "Текст для эмбеддинга не может быть пустым и должен быть строкой."
            )

        vector = self.model.encode(text)
        return vector.tolist()

    def encode_query(self, text: str) -> List[float]:
        """Для поисковых запросов (добавляет префикс query)"""
        return self._encode(f"query: {text}")

    def encode_passage(self, text: str) -> List[float]:
        """Для документов (добавляет префикс passage)"""
        return self._encode(f"passage: {text}")
