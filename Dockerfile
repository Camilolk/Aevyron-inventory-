FROM node:22-alpine AS frontend
WORKDIR /build
COPY frontend/ .
RUN npm install && npm run build

FROM python:3.12-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/app ./app
COPY --from=frontend /build/dist ./static
RUN useradd -m inventory && chown -R inventory:inventory /app
USER inventory
ENV AEVYRON_DB=/app/inventory.sqlite3
CMD ["python","-m","app.render_entry"]
