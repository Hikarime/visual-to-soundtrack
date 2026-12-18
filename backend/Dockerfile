# Backend: FastAPI (prediction, RAG, agent, video rendering).
# Build from the repository root (the image also needs catalog/ and rag/index/):
#   python scripts/fetch_catalog_audio.py
#   docker build -f backend/Dockerfile -t hikarime/visual-to-soundtrack-backend .
FROM python:3.13-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app

COPY backend/requirements.txt backend/requirements.txt
RUN pip install -r backend/requirements.txt

# Trained model (in backend/app/artifacts), catalog metadata and audio, precomputed RAG vectors
COPY backend/app backend/app
COPY catalog/catalog.json catalog/catalog.json
COPY catalog/audio catalog/audio
COPY rag/index rag/index
COPY ATTRIBUTION.md ATTRIBUTION.md

# Uploaded images and rendered videos live in /app/media (a volume in docker-compose.yml)
RUN useradd --create-home --uid 10001 vts && mkdir -p /app/media && chown vts /app/media
USER vts

EXPOSE 8000
# Healthy only when the model, the catalog, MongoDB and the licence-document index are all ready.
HEALTHCHECK --interval=15s --timeout=5s --start-period=60s --retries=5 \
    CMD python -c "import json, urllib.request as u; h = json.load(u.urlopen('http://127.0.0.1:8000/api/health', timeout=4)); raise SystemExit(0 if h['model'] and h['mongo'] and h['catalog_tracks'] > 0 and h['rag_chunks'] > 0 else 1)"
CMD ["uvicorn", "app.main:app", "--app-dir", "backend", "--host", "0.0.0.0", "--port", "8000"]
