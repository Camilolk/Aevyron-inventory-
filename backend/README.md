# Aevyron Inventory API — MVP

**Español:** API de inventario con Python y FastAPI. Guarda datos en SQLite (inventory.sqlite3). PostgreSQL, la interfaz web y la IA siguen pendientes.

**English:** Inventory API built with Python and FastAPI. Data persists in SQLite (inventory.sqlite3). PostgreSQL, frontend and AI remain planned.

## Run / Ejecutar

Requires Python 3.10+.

```bash
cd backend
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows: .venv\\Scripts\\activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` to use Swagger UI.

## Test / Probar

```bash
cd backend
python -m pytest -q
```

## API endpoints
- `GET /health`
- `GET /products`
- `POST /products`
- `POST /products/{product_id}/movements`
- `GET /products/{product_id}/movements`
- `GET /dashboard`

## Example

```bash
curl -X POST http://127.0.0.1:8000/products -H "Content-Type: application/json" -d '{"sku":"SKU-001","name":"Cable USB","price":"12000.00","stock":8,"min_stock":3}'
curl http://127.0.0.1:8000/dashboard
```
