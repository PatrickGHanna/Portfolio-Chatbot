"""Chat API router."""
import logging

from fastapi import APIRouter, Depends

from app.dependencies import verify_api_key
from app.models.schemas import ChatRequest, ChatResponse
from app.services.rag import RAGService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])
rag_service = RAGService()


@router.post("", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    _: None = Depends(verify_api_key),
) -> ChatResponse:
    """
    Process a chat message and return a response based on the portfolio knowledge base.
    Requires X-API-Key header matching CHATBOT_API_KEY.
    """
    logger.info("Chat request received: %s", request.message[:50])
    response_text = rag_service.query(request.message)
    return ChatResponse(response=response_text)
