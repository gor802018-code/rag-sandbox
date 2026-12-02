import logging
from typing import Any, Optional, Dict

from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from src.core.config import settings
from src.core.messages import (
    SYSTEM_PROMPT_DATA_CLEANER,
    HUMAN_PROMPT_DATA_CLEANER,
)

logger = logging.getLogger(__name__)


class DataCleaner:
    def __init__(self):
        # Инициализируем LLM (можно взять модель поменьше для скорости)
        self.llm = ChatOllama(
            model=settings.LLM.MODEL,
            temperature=0.0,
        )
        self.prompt = ChatPromptTemplate.from_messages(
            [
                ("system", SYSTEM_PROMPT_DATA_CLEANER),
                ("human", HUMAN_PROMPT_DATA_CLEANER),
            ]
        )
        self.chain = self.prompt | self.llm | StrOutputParser()

    def _is_valid_by_llm(self, text: str) -> bool:
        """Спрашивает у LLM, является ли текст квартирой"""
        try:
            # Берем только первые 200 символов (чтобы не тратить ресурсы)
            short_text = text[:200]
            answer = self.chain.invoke({"text": short_text}).strip().upper()
            return "ДА" in answer
        except Exception as e:
            logger.error(f"Ошибка LLM-фильтра: {e}")
            return True  # Если LLM упала, лучше пропустить (fail-open)

    @classmethod
    def clean_item(
        cls, raw_item: Any, use_llm: bool = False
    ) -> Optional[Dict[str, Any]]:
        # TODO: реализовать парсинг raw_item (URL, цена, заголовок)
        # Если use_llm=True, раскомментировать проверку ниже:
        # if use_llm and not cleaner._is_valid_by_llm(raw_item.get("title", "")):
        #     logger.info(f"LLM отсеяла: {raw_item.get('title')}")
        #     return None
        return raw_item
