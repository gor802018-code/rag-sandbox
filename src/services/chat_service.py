import logging
from sqlalchemy.orm import Session
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_ollama.chat_models import ChatOllama

from src.services.filter_service import ResultFilter
from src.services.search_services import SearchService
from src.core.config import settings

logger = logging.getLogger(__name__)

class ChatService:
    def __init__(self, db: Session):
        self.search_service = SearchService(db)
        self.llm = ChatOllama(
            model=settings.OLLAMA_MODEL,
            temperature=settings.LLM_TEMPERATURE_MODEL,
            base_url=settings.BASE_URL,

        )
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """Ты — вежливый и дружелюбный эксперт по недвижимости. 
               Твоя задача — помогать клиентам искать квартиры.
               Если клиент здоровается, вежливо поздоровайся в ответ и предложи помощь.
               Если клиент ищет квартиру — порекомендуй лучший вариант из контекста.
               """),

            ('human', """
            Пользователь искал: "{query}"
            
            Вот лучше варианты из базы данных:
            {context}
            
            Порекомендуй пользователю лучший вариант. 
            ВАЖНО: НЕ выводи технические цифры (score, совпадения) в ответе. 
            Просто опиши квартиру словами. Если все совпадения ниже 0.8, 
            вежливо скажи, что подходящих квартир не нашлось.
        """)
        ])
        # Цепочка: Промпт -> LLM -> Парсер (чтобы сразу получить строку, а не объект)

        self.chain = self.prompt | self.llm | StrOutputParser()

    def generate_answer(self, query: str, limit: int = 5) -> str:

        # В ChatService.generate_answer
        if query.lower() in ["привет", "здравствуйте", "как дела", "спасибо"]:
            return "Здравствуйте! Я консультант по недвижимости. Какую квартиру вы ищете?"

        # 1. Поиск
        results = self.search_service.search(query, limit=limit)

        # 2. Фильтрация (отсекаем мусор с низким score)
        good_results = ResultFilter.filter_by_score(results, min_score=settings.MIN_SCORE_THRESHOLD)

        # 3. Если после фильтрации ничего не осталось
        if not good_results:
            return "К сожалению, по вашему запросу ничего не найдено."

        # 4. Формируем контекст ТОЛЬКО из хороших результатов
        context = "\n".join(f"- {apt.description}" for apt, score in good_results)

        # 5. Генерация
        logger.info(f"LLM генерирует ответ для: {query}")
        answer = self.chain.invoke({
            "query": query,
            "context": context
        })

        return answer

