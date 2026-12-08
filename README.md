# Aevyron Inventory

[![Inventory CI](https://github.com/Camilolk/Aevyron-inventory-/actions/workflows/ci.yml/badge.svg)](https://github.com/Camilolk/Aevyron-inventory-/actions)

Bilingual inventory management portfolio project built with React, TypeScript, FastAPI and SQLite.

## Features / Funcionalidades

- Product catalog, SKU, stock movements and low-stock alerts.
- Persistent categories and suppliers.
- Session authentication and administrator, supervisor and warehouse roles.
- CSV, Excel and PDF reports.
- Bilingual rule-based inventory analytics assistant (no external AI API).
- Spanish/English interface and light/dark modes.
- Docker Compose and automated backend/frontend checks.

## Quick start / Inicio rápido

Requires Docker Compose.

```bash
git clone https://github.com/Camilolk/Aevyron-inventory-.git
cd Aevyron-inventory-
docker compose up -d --build
docker compose exec backend python -m app.bootstrap
docker compose exec backend python -m app.demo
```

Open http://localhost:8080 and sign in using the administrator credentials you created. The optional demo command requires an empty inventory and creates fictional records.

Abre http://localhost:8080 e inicia sesión con el administrador que acabas de crear. El comando demo es opcional y requiere un inventario vacío.

## Architecture

Browser → React/TypeScript → Nginx → FastAPI → SQLite persistent volume.

See [deployment instructions](docs/DEPLOYMENT.md) and [architecture](docs/ARCHITECTURE.md).

## Project status

Portfolio MVP under validation. Not a production-ready SaaS. Public deployment requires HTTPS, rate limiting, backups and security review. The analytics assistant uses deterministic rules, not a generative language model. PostgreSQL and external LLM integration are future work.

## Author

[Jhon Stiven Goez Miranda](https://github.com/Camilolk)
