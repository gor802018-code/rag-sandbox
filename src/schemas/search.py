from pydantic import BaseModel, Field


class ApartmentSearchResult(BaseModel):
    """Одна найденная квартира"""
    id: int
    description: str
    score: float = Field(..., description="Сходство от 0 до 1")


class SearchResponse(BaseModel):
    """Общая обертка для ответа поиска"""
    query: str = Field(..., description="Исходный поисковый запрос")
    # Обязательный параметр (Field(...))
    results: list[ApartmentSearchResult] = Field(..., description="Список найденных квартир")
    # список, и каждый элемент в этом списке должен соответствовать схеме ApartmentSearchResult
