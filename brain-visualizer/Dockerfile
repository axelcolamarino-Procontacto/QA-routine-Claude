# Cortex (brain-visualizer) — imagen para Cloud Run.
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Cloud Run inyecta $PORT (8080 por defecto). Local: docker run -e PORT=8001
ENV PORT=8080
CMD exec uvicorn server:app --host 0.0.0.0 --port ${PORT}
