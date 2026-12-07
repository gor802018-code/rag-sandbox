import logging
import re
from typing import Any
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from src.core.config import settings

logger = logging.getLogger(__name__)


class RuleBasedFilter:
    """Быстрый фильтр по правилам (URL, цена, ключевые слова)"""

    @staticmethod
    def validate(raw_item: Any) -> bool:
        url = getattr(raw_item, "url", "").lower()
        title = getattr(raw_item, "title", "").lower()
        price_str = getattr(raw_item, "price", "")

        # 1. URL фильтр
        if "/kvartiry/" not in url and "/komnaty/" not in url:
            return False

        # 2. Заголовок
        if "квартира" not in title and "кв." not in title and "комната" not in title:
            return False

        # 3. Цена
        digits = re.sub(r"[^\d]", "", str(price_str))
        if not digits or int(digits) < settings.SEARCH.MIN_SCORE_THRESHOLD:
            return False

        return True


class LLMFilter:
    """Умный фильтр на базе LLM (для сложных случаев)"""

    def __init__(self):
        self.llm = ChatOllama(
            model=settings.LLM.MODEL, temperature=0.0, base_url=settings.LLM.BASE_URL
        )
        self.prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "Ты — строгий фильтр недвижимости. Отвечай только 'ДА' или 'НЕТ'.",
                ),
                ("human", "Это объявление о продаже/аренде квартиры?\n\nТекст: {text}"),
            ]
        )
        self.chain = self.prompt | self.llm | StrOutputParser()

    def validate(self, text: str) -> bool:
        try:
            answer = self.chain.invoke({"text": text[:200]}).strip().upper()
            return "ДА" in answer
        except Exception as e:
            logger.error(f"Ошибка LLM-фильтра: {e}")
            # Если LLM упала, лучше пропустить (или отсеять, зависит от бизнеса)
            return True
