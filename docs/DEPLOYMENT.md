# Local deployment / Despliegue local

Requires Docker with Compose.

```sh
docker compose up -d --build
docker compose exec backend python -m app.bootstrap
```

Open http://localhost:8080 and sign in with the administrator created interactively.
Data persists in the inventory_data volume. Do not delete that volume unless you intend to erase inventory.

This configuration binds to localhost only. Public deployment requires HTTPS, login rate limiting, backups, security review and production configuration. Docker builds have not yet been verified.
