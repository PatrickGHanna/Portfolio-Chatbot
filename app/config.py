"""Application configuration."""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # API authentication - BFF must send this key
    chatbot_api_key: str = ""

    # Ollama configuration
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2"
    ollama_embedding_model: str = "nomic-embed-text"

    # RAG / ChromaDB
    chroma_persist_directory: str = "./chroma_data"
    chroma_collection_name: str = "portfolio_knowledge"

    # Request limits
    max_input_length: int = 500
    request_timeout_seconds: int = 30

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
