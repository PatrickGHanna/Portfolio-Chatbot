#!/usr/bin/env python3
"""
Ingest knowledge base documents into ChromaDB for RAG.

Run this script before starting the chatbot (or as part of Docker build).
Place your data files in the data/ directory:
  - resume.json
  - about.txt
  - linkedin.txt (optional)
"""
import json
import logging
import os
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv

load_dotenv()

from llama_index.core import VectorStoreIndex, StorageContext, Settings, Document
from llama_index.core.node_parser import SentenceSplitter
from llama_index.embeddings.ollama import OllamaEmbedding
from llama_index.vector_stores.chroma import ChromaVectorStore
import chromadb

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CHROMA_DIR = Path(__file__).resolve().parent.parent / "chroma_data"
COLLECTION_NAME = "portfolio_knowledge"
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
EMBEDDING_MODEL = os.getenv("OLLAMA_EMBEDDING_MODEL", "nomic-embed-text")


def load_resume_json(path: Path) -> str:
    """Flatten resume.json into searchable text (matches portfolio Data/resume.json structure)."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    parts = []
    if "summary" in data:
        parts.append(f"Summary: {data['summary']}")
    if "contact" in data:
        c = data["contact"]
        parts.append(f"Contact: {c.get('email', '')} | LinkedIn: {c.get('linkedIn', '')}")
    if "coreCompetencies" in data:
        for comp in data["coreCompetencies"]:
            cat = comp.get("category", "")
            items = comp.get("items", [])
            parts.append(f"Core competency - {cat}: {', '.join(items)}")
    if "technicalSkills" in data:
        ts = data["technicalSkills"]
        if isinstance(ts, dict) and "sections" in ts:
            for sec in ts["sections"]:
                name = sec.get("name", "")
                skills = sec.get("skills", [])
                parts.append(f"Technical skills - {name}: {', '.join(skills)}")
        else:
            parts.append(f"Technical skills: {json.dumps(ts)}")
    if "experience" in data:
        for exp in data["experience"]:
            desc = exp.get("description", "")
            parts.append(
                f"Experience: {exp.get('position', '')} at {exp.get('company', '')} "
                f"({exp.get('startDate', '')} - {exp.get('endDate', '')}). {desc}"
            )
            for ach in exp.get("achievements", []):
                parts.append(f"  - {ach.get('text', '')}")
                for sub in ach.get("subAchievements", []):
                    parts.append(f"    - {sub}")
    if "education" in data:
        for edu in data["education"]:
            parts.append(
                f"Education: {edu.get('degree', '')} at {edu.get('institution', '')} "
                f"({edu.get('graduationDate', '')})"
            )
    if "certifications" in data and data["certifications"]:
        parts.append("Certifications: " + ", ".join(data["certifications"]))

    return "\n\n".join(parts)


def load_text_file(path: Path) -> str:
    """Load a plain text file."""
    with open(path, encoding="utf-8") as f:
        return f.read().strip()


def main() -> None:
    """Load documents, chunk, embed, and store in ChromaDB."""
    documents: list[Document] = []

    # Resume
    resume_path = DATA_DIR / "resume.json"
    if resume_path.exists():
        logger.info("Loading resume.json")
        text = load_resume_json(resume_path)
        documents.append(Document(text=text, metadata={"source": "resume"}))
    else:
        logger.warning("resume.json not found - create it from your portfolio Data/resume.json")

    # About
    about_path = DATA_DIR / "about.txt"
    if about_path.exists():
        logger.info("Loading about.txt")
        text = load_text_file(about_path)
        documents.append(Document(text=text, metadata={"source": "about"}))
    else:
        logger.warning("about.txt not found - add your about page content")

    # LinkedIn (optional)
    linkedin_path = DATA_DIR / "linkedin.txt"
    if linkedin_path.exists():
        logger.info("Loading linkedin.txt")
        text = load_text_file(linkedin_path)
        documents.append(Document(text=text, metadata={"source": "linkedin"}))

    if not documents:
        logger.error("No documents found. Add resume.json and/or about.txt to data/")
        sys.exit(1)

    # Configure embeddings
    Settings.embed_model = OllamaEmbedding(
        model_name=EMBEDDING_MODEL,
        base_url=OLLAMA_BASE_URL,
    )

    # Chunk documents
    parser = SentenceSplitter(chunk_size=512, chunk_overlap=50)
    nodes = parser.get_nodes_from_documents(documents)

    # Create ChromaDB collection and index
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    chroma_client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    chroma_client.delete_collection(COLLECTION_NAME)
    chroma_collection = chroma_client.create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )
    vector_store = ChromaVectorStore(chroma_collection=chroma_collection)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)

    index = VectorStoreIndex(nodes, storage_context=storage_context)
    index.storage_context.persist(persist_dir=str(CHROMA_DIR))

    logger.info("Ingestion complete. %d nodes stored in ChromaDB.", len(nodes))


if __name__ == "__main__":
    main()
