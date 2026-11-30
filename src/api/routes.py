from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from src.api.dependecies import get_db
from src.services.chat_service import ChatService
from src.schemas.chat import ChatRequest, ChatResponse  # Импортируем новую схему

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)  # <-- POST вместо GET
def chat_with_llm(
        payload: ChatRequest,  # <-- Принимаем тело запроса
        db: Session = Depends(get_db)
):
    service = ChatService(db)

    # Берем текст из Pydantic-схемы
    answer = service.generate_answer(payload.query)

    return ChatResponse(query=payload.query, answer=answer)