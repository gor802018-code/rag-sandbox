import logging
from typing import List, Union
import numpy as np
from sentence_transformers import SentenceTransformer

# Настраиваем логирование, чтобы видеть, что происходит в консоли
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Embedding:
    """
    Сервис для превращения текста в векторы (эмбеддинги).
    Учебная версия: пока просто оборачиваем модель
    """

    def __init__(self, model_name:str = 'intfloat/multilingual-e5-small'):
        """
        При создании сервиса мы загружаем модель в память.
        Мы делаем это один раз, чтобы не загружать ее на каждый запрос
        """
        logger.info(f'Загрузка модели - {model_name}')
        # Загружаем модель через sentence-transformers
        self.model = SentenceTransformer(model_name)
        # Получаем размерность вектора (для e5-small это 384)
        self.dimension = self.model.get_sentence_embedding_dimension()
        logger.info(f'Модель загружена. Размерность вектора: {self.dimension}')

    def encode_text(self, text:str) -> List[float]:
        """
        принимает строку, возвращает вектор (список чисел)
        :param text: текст
        :return: вектор
        """
        if not text:
            logger.warning(f'Получен пустой текст: {len(text)}')
        elif not isinstance(text, str):
            logger.warning(f'Получена не строка: {type(text)}')
            return []

        # Превращаем текст в вектор
        # model.encode возвращает numpy array, нам нужно преобразовать его в обычный список list[float]
        vector = self.model.encode(text)

        # Возвращаем как список float (это нужно для сохранения в БД)
        return vector.tolist()

