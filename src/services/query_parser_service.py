import logging
from langchain_ollama.chat_models import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from src.core.config import settings
from src.schemas.search import ExtractFilter

logger = logging.getLogger(__name__)


class QueryParser:
    """
    Извлекает структурированные фильтры (DSE) из текста пользователя
    """

    def __init__(self):
        self.llm = ChatOllama(
            model=settings.LLM.MODEL,
            temperature=settings.LLM.TEMPERATURE,
            base_url=settings.LLM.BASE_URL,
        )

        self.filter_extractor = self.llm.with_structured_output(ExtractFilter)

        self.prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """Ты — парсер запросов недвижимости.
                        Извлеки фильтры. Базовые поля (rooms, max_price, district) заполни явно.
                        Все остальные параметры (area, floor, has_balcony) положи в 'extra_filters'.
                        В 'semantic_query' верни текст без цифр.

                        Пример: "трешка площадью от 100 квадратов до 150 млн"
                        -> rooms: 3, max_price: 15000000, extra_filters: {"min_area": 100}, semantic_query: "трешка"
                        """,
                ),
                ("human", "{query}"),
            ]
        )

        self.chain = self.prompt | self.filter_extractor

    def parse(self, query: str) -> ExtractFilter:
        """Возвращает объект с фильтрами и очищенным текстом"""

        try:
            logger.info(f"QueryParser: извлечение фильтров из '{query}'")
            result = self.chain.invoke({"query": query})
            return result
        except Exception as e:
            logger.error(f"QueryParser ошибка: {e}")
            return ExtractFilter(filters={}, semantic_query=query)
