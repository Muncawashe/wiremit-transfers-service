# Build from the repo root: docker build -f backend/Dockerfile .
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DATABASE_PATH=/data/wiremit.db

WORKDIR /app

# Install dependencies first so code changes reuse this layer
COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

COPY db/ db/
COPY backend/app/ backend/app/
COPY frontend/ frontend/

# Run as non-root; /data holds the SQLite volume
RUN useradd --create-home --uid 1000 appuser \
    && mkdir -p /data \
    && chown appuser:appuser /data
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"

# Build and seed the DB once, then serve
CMD ["sh", "-c", "python db/init_db.py && exec uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port 8000"]
