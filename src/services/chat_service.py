import logging
from sqlalchemy.orm import Session
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_ollama.chat_models import ChatOllama

from src.services.filter_service import ResultFilter
from src.services.search_services import SearchService
from src.core.config import settings
from src.core.messages import (
    SYSTEM_PROMPT_CHAT,
    HUMAN_PROMPT_CHAT,
    GREETING_RESPONSE,
    ERROR_NOT_FOUND,
)

logger = logging.getLogger(__name__)


class ChatService:
    def __init__(self, db: Session):
        self.search_service = SearchService(db)
        self.llm = ChatOllama(
            model=settings.LLM.MODEL,
            temperature=settings.LLM.TEMPERATURE,
            base_url=settings.LLM.BASE_URL,
        )
        self.prompt = ChatPromptTemplate.from_messages(
            [("system", SYSTEM_PROMPT_CHAT), ("human", HUMAN_PROMPT_CHAT)]
        )
        # Цепочка: Промпт -> LLM -> Парсер (чтобы сразу получить строку, а не объект)

        self.chain = self.prompt | self.llm | StrOutputParser()

    def generate_answer(self, query: str, limit: int = 5) -> str:
        # В ChatService.generate_answer
        if query.lower() in ["привет", "здравствуйте", "как дела", "спасибо"]:
            return GREETING_RESPONSE

        # 1. Поиск
        results = self.search_service.search(query, limit=limit)

        # 2. Фильтрация (отсекаем мусор с низким score)
        good_results = ResultFilter.filter_by_score(
            results, min_score=settings.SEARCH.MIN_SCORE_THRESHOLD
        )

        # 3. Если после фильтрации ничего не осталось
        if not good_results:
            return ERROR_NOT_FOUND

        # 4. Формируем контекст ТОЛЬКО из хороших результатов
        context = "\n".join(f"- {apt.description}" for apt, score in good_results)

        # 5. Генерация
        logger.info(f"LLM генерирует ответ для: {query}")
        answer = self.chain.invoke({"query": query, "context": context})

        return answer
