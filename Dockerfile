FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/ ./app/
COPY scripts/ ./scripts/
COPY data/ ./data/

# Run ingestion (requires Ollama to be available at build time, or run at runtime)
# For local dev, run ingest.py manually after Ollama is up
# ENV OLLAMA_BASE_URL=http://host.docker.internal:11434
# RUN python scripts/ingest.py || true

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
