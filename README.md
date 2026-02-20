# Portfolio Chatbot

A RAG-based chatbot that answers questions about the portfolio owner. Uses a local LLM (Ollama) and ChromaDB for retrieval-augmented generation.

## Architecture

- **FastAPI** - Chat API with API key authentication
- **LlamaIndex** - RAG pipeline (retrieval + generation)
- **Ollama** - Local LLM (Llama, Mistral, etc.) and embeddings
- **ChromaDB** - Vector store for semantic search

The portfolio frontend calls the portfolio .NET API (BFF), which proxies requests to this service with rate limiting and authentication.

## Prerequisites

- Python 3.11+
- [Ollama](https://ollama.ai/) installed and running locally
- Recommended models: `ollama pull llama3.2` and `ollama pull nomic-embed-text`

## Quick Start

### 1. Create virtual environment

```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
# source .venv/bin/activate  # Linux/Mac
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment

```bash
copy .env.example .env
# Edit .env and set CHATBOT_API_KEY
```

### 4. Add knowledge base data

- Copy `resume.json` from your portfolio backend `Data/` folder to `data/resume.json`
- Create `data/about.txt` with your about page content
- Optionally add `data/linkedin.txt` with LinkedIn profile export

### 5. Ingest documents

```bash
python scripts/ingest.py
```

### 6. Run the chatbot

```bash
uvicorn app.main:app --reload --port 8000
```

API: http://localhost:8000  
Docs: http://localhost:8000/docs

### 7. Test the chat endpoint

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-secret-api-key-here" \
  -d "{\"message\": \"What are Patrick's key skills?\"}"
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| CHATBOT_API_KEY | API key for BFF authentication (required) | - |
| OLLAMA_BASE_URL | Ollama server URL | http://localhost:11434 |
| OLLAMA_MODEL | LLM model name | llama3.2 |
| OLLAMA_EMBEDDING_MODEL | Embedding model | nomic-embed-text |
| CHROMA_PERSIST_DIRECTORY | ChromaDB storage path | ./chroma_data |
| MAX_INPUT_LENGTH | Max user message length | 500 |
| REQUEST_TIMEOUT_SECONDS | LLM request timeout | 30 |

## Docker

```bash
docker build -t portfolio-chatbot .
docker run -p 8000:8000 -e CHATBOT_API_KEY=your-key portfolio-chatbot
```

Note: For Docker, Ollama typically runs on the host. Use `host.docker.internal` (Windows/Mac) or host network for Ollama URL.

## Project Structure

```
├── app/
│   ├── main.py           # FastAPI app
│   ├── config.py         # Settings
│   ├── dependencies.py   # API key auth
│   ├── models/schemas.py # Request/response models
│   ├── routers/chat.py   # POST /chat endpoint
│   └── services/rag.py   # RAG pipeline
├── data/                 # Knowledge base (resume.json, about.txt, etc.)
├── scripts/ingest.py     # Document ingestion
├── requirements.txt
├── Dockerfile
└── .env.example
```
