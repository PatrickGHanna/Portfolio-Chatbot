"""RAG (Retrieval Augmented Generation) service for answering questions about the portfolio owner."""
import logging
from typing import Optional

from llama_index.core import VectorStoreIndex, StorageContext, Settings
from llama_index.core.node_parser import SentenceSplitter
from llama_index.embeddings.ollama import OllamaEmbedding
from llama_index.llms.ollama import Ollama
from llama_index.vector_stores.chroma import ChromaVectorStore
import chromadb

from app.config import settings

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a helpful assistant that answers questions about Patrick Hanna based on his resume, about page, and professional background.

Rules:
- Only answer from the provided context. If the context doesn't contain the answer, say "I don't have that information in my knowledge base."
- Be concise and friendly.
- If asked about skills, experience, education, or interests, use the context to respond accurately.
"""


class RAGService:
    """Service for querying the knowledge base and generating responses via Ollama."""

    def __init__(self) -> None:
        self._index: Optional[VectorStoreIndex] = None

    def _get_index(self) -> VectorStoreIndex:
        """Lazily load the vector store index."""
        if self._index is not None:
            return self._index

        # Configure LlamaIndex to use Ollama
        Settings.embed_model = OllamaEmbedding(
            model_name=settings.ollama_embedding_model,
            base_url=settings.ollama_base_url,
        )
        Settings.llm = Ollama(
            model=settings.ollama_model,
            base_url=settings.ollama_base_url,
            request_timeout=settings.request_timeout_seconds,
        )

        # Connect to ChromaDB
        chroma_client = chromadb.PersistentClient(path=settings.chroma_persist_directory)
        chroma_collection = chroma_client.get_or_create_collection(
            name=settings.chroma_collection_name,
            metadata={"hnsw:space": "cosine"},
        )
        vector_store = ChromaVectorStore(chroma_collection=chroma_collection)
        storage_context = StorageContext.from_defaults(vector_store=vector_store)

        self._index = VectorStoreIndex.from_vector_store(
            vector_store=vector_store,
            storage_context=storage_context,
        )
        return self._index

    def query(self, question: str) -> str:
        """Retrieve relevant context and generate a response."""
        index = self._get_index()
        query_engine = index.as_query_engine(
            similarity_top_k=4,
            system_prompt=SYSTEM_PROMPT,
        )
        response = query_engine.query(question)
        return str(response).strip()
