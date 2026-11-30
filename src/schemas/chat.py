from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Схема для входящего запроса в чат"""
    query:str = Field(..., min_length=1, description='Текст запроса пользователя')

class ChatResponse(BaseModel):
    query:str
    answer:str = Field(..., description='Текстовый ответ от LLM')
