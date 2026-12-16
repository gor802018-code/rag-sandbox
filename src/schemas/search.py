from typing import Dict, Any, Optional
import re
from pydantic import BaseModel, Field, field_validator


class ApartmentSearchResult(BaseModel):
    """Одна найденная квартира"""

    id: int
    description: str
    score: float = Field(..., description="Сходство от 0 до 1")


class SearchResponse(BaseModel):
    """Общая обертка для ответа поиска"""

    query: str = Field(..., description="Исходный поисковый запрос")
    # Обязательный параметр (Field(...))
    results: list[ApartmentSearchResult] = Field(
        ..., description="Список найденных квартир"
    )
    # список, и каждый элемент в этом списке должен соответствовать схеме ApartmentSearchResult


class ExtractFilter(BaseModel):
    """Гибридная схема: жесткие поля для базовых фильтров + динамический словарь для остального"""

    # Жесткие поля (для базовых фильтров)
    rooms: Optional[int] = Field(None, description="Количество комнат")
    max_price: Optional[int] = Field(None, description="Максимальная цена")
    district: Optional[str] = Field(None, description="Район")

    filters: Dict[str, Any] = Field(
        default_factory=dict,
        description="Дополнительные параметры (например, {'area': 50})",
    )

    semantic_query: str = Field(
        ...,
        description="Очищенный текстовый запрос для векторного поиска (без цифр и фильтров)",
    )

    @field_validator("semantic_query")
    @classmethod
    def clean_semantic_query(cls, v: str) -> str:
        cleaned = re.sub(r"\d+", "", v)
        # Убираем цифры

        bad_words = ["млн", "руб", "тыс", "этаж"]
        for bad_word in bad_words:
            cleaned = cleaned.replace(bad_word, "")
            # Заменяем слова пустой

        result = "".join(cleaned.split()).strip()
        # Избавляемся от лишних пробелов

        return result

    # Валидатор для одиночных полей (district)
    @field_validator("district", mode="before")
    @classmethod
    def empty_str_to_none(cls, v):
        if v.strip() == "":
            return None
        return v

    # Валидатор для словаря extra_filters
    @field_validator("filters", mode="before")
    @classmethod
    def clean_extra_filters(cls, v: dict) -> dict:
        if not isinstance(v, dict):
            return v
        # Убираем пустые строки и None из словаря
        return {k: val for k, val in v.items() if val is not None and val != ""}
