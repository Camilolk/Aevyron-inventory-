# Arquitectura / Architecture

## MVP actual / Current MVP
- `backend/app/main.py`: FastAPI application and in-memory product/movement logic.
- `backend/tests/`: API tests with pytest and TestClient.
- No authentication, durable database, frontend, or AI yet.
- The in-memory store resets on restart; this is a **learning prototype**, not a production service.

## Arquitectura objetivo / Target architecture

```text
React + TypeScript (planned)
           |
        REST API
           |
      FastAPI/Python
           |
    PostgreSQL (planned)
           |
 Optional AI queries (planned; controlled access)
```

## Domain rules / Reglas de dominio
- Every product has a unique SKU.
- Stock and prices must be non-negative.
- Movements have a positive quantity and an `in` or `out` kind.
- Stock-out is rejected if available stock is insufficient.
- Every accepted movement is recorded with its resulting stock balance.

## Security backlog / Pendientes de seguridad
Persistent storage and database transactions, JWT/session authentication, role-based permissions, rate limiting, pagination, input constraints, secrets management, audit metadata, and automated dependency checks.
