FROM python:3.12-slim

RUN pip install --no-cache-dir uv

WORKDIR /app

COPY pyproject.toml /app/pyproject.toml
COPY README.md /app/README.md
COPY apps/api /app/apps/api
COPY packages/contracts /app/packages/contracts
COPY packages/orbit-engine /app/packages/orbit-engine
COPY packages/ai-core /app/packages/ai-core
COPY data /app/data

RUN uv sync --project apps/api

EXPOSE 8000

CMD ["uv", "run", "--project", "apps/api", "uvicorn", "orbit_api.main:app", "--host", "0.0.0.0", "--port", "8000"]

