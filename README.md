# Aevyron Inventory

[![Inventory CI](https://github.com/Camilolk/Aevyron-inventory-/actions/workflows/ci.yml/badge.svg)](https://github.com/Camilolk/Aevyron-inventory-/actions)

Bilingual inventory management portfolio project built with React, TypeScript, FastAPI and SQLite.

## Live demo / Demostración pública

**[Explore Aevyron Inventory →](https://aevyron-inventory.onrender.com)**

Select **Explore demo / Explorar demo** to enter without registration. The guest account is intended for read-only exploration of fictional inventory, reports and analytics.

Demo gratuita para reclutadores y empresas: consulta productos, existencias, categorías, proveedores e informes sin crear una cuenta.

The free Render instance may take a minute or longer to wake up. Its SQLite storage is ephemeral; never upload confidential or real business data to this shared demo.

## Features / Funcionalidades

- Product catalog, SKU, stock movements and low-stock alerts.
- Inventory valuation in COP and category/stock status charts.
- Public guest access with read-only permissions.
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

Local: Browser → React/TypeScript → Nginx → FastAPI → SQLite persistent volume.

Hosted demo: React static assets and FastAPI mounted under /api in a single Docker service on Render, with ephemeral SQLite.

See [deployment instructions](docs/DEPLOYMENT.md) and [architecture](docs/ARCHITECTURE.md).

## Project status

Portfolio MVP under validation. Not a production-ready SaaS. Public deployment requires HTTPS, rate limiting, backups and security review. The analytics assistant uses deterministic rules, not a generative language model. PostgreSQL and external LLM integration are future work.

## Author

[Jhon Stiven Goez Miranda](https://github.com/Camilolk)
