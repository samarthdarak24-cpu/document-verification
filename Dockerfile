FROM node:20-slim AS web
WORKDIR /web
COPY frontend/package*.json ./
RUN npm install --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY backend/requirements.txt ./backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt
COPY backend/ ./backend/
COPY --from=web /web/dist ./frontend/dist
COPY render_serve.py ./
ENV DATABASE_URL=sqlite:////app/backend/docutrace.db \
    UPLOAD_DIR=/app/backend/storage/documents \
    REPORT_DIR=/app/backend/storage/reports \
    OCR_ENABLED=false
EXPOSE 8000
CMD ["python", "render_serve.py"]
