# Servicio público de la pestaña Inicio de Cortex en Slack.
FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app
RUN pip install --no-cache-dir fastapi==0.115.0 uvicorn==0.30.0 google-cloud-storage==2.18.2 google-cloud-secret-manager==2.20.2
COPY cortex_slack_app.py estilos.html cortex-sim.js ./
ENV PORT=8080
CMD exec uvicorn cortex_slack_app:app --host 0.0.0.0 --port ${PORT}
