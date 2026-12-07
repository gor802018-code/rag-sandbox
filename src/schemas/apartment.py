from typing import Optional

from pydantic import BaseModel, Field


class ApartmentRequest(BaseModel):
    """Схема для создания новой квартиры"""

    description: str = Field(..., min_length=1, max_length=1000)
    # Добавляем структурированные поля (все опциональные)
    price: Optional[int] = None
    rooms: Optional[int] = None
    area: Optional[float] = None
    floor: Optional[int] = None
    district: Optional[str] = None
    source_url: Optional[str] = None


class ApartmentResponse(BaseModel):
    """Схема для ответа с данными квартиры"""

    id: int
    description: str

    # Вектор не отдаем пользователю, он ему не нужен

    class Config:
        from_attributes = (
            True  # Позволяет Pydantic читать данные из SQLAlchemy-объектов
        )
