FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir uv

WORKDIR /app

COPY pyproject.toml ./
COPY src ./src
COPY alembic.ini ./
COPY alembic ./alembic

RUN uv pip install --system --no-cache .

COPY docker-entrypoint.sh ./
RUN chmod +x docker-entrypoint.sh

# Warm the fastembed model cache at build time so first request isn't slow
# and the container works without internet access to Hugging Face at runtime.
RUN python -c "from fastembed import TextEmbedding; TextEmbedding(model_name='BAAI/bge-small-en-v1.5')"

EXPOSE 8000

ENTRYPOINT ["./docker-entrypoint.sh"]
CMD ["uvicorn", "longevity_radar.main:app", "--host", "0.0.0.0", "--port", "8000"]
