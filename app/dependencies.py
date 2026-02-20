"""FastAPI dependencies - API key authentication."""
from fastapi import Header, HTTPException, status

from app.config import settings


async def verify_api_key(x_api_key: str | None = Header(default=None)) -> None:
    """Validate that the request includes a valid API key from the BFF."""
    if not settings.chatbot_api_key:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Chatbot API key not configured",
        )
    if not x_api_key or x_api_key != settings.chatbot_api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key",
        )
