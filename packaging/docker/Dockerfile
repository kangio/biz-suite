FROM node:22-bookworm AS frontend-builder

WORKDIR /src/frontend

COPY frontend/package*.json ./
RUN npm ci

COPY frontend/ ./
RUN npm run build


FROM python:3.13-slim AS app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app/backend

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY backend ./backend
COPY --from=frontend-builder /src/frontend/dist ./frontend/dist
COPY packaging/docker/entrypoint.sh ./entrypoint.sh

RUN chmod +x ./entrypoint.sh

ENV DJANGO_DEBUG=0
ENV DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
ENV BIZSUITE_DATA_DIR=/app/data
ENV BIZSUITE_DB_PATH=/app/data/app.sqlite3
ENV BIZSUITE_MEDIA_DIR=/app/data/media
ENV BIZSUITE_BACKUP_DIR=/app/data/backups

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD curl -fsS http://127.0.0.1:8000/api/health/ || exit 1

CMD ["./entrypoint.sh"]
