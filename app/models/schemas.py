"""Pydantic schemas for request/response models."""
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Incoming chat message from BFF."""

    message: str = Field(..., min_length=1, max_length=500)


class ChatResponse(BaseModel):
    """Response containing the LLM-generated answer."""

    response: str
