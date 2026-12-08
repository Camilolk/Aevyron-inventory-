# Local deployment / Despliegue local

Requires Docker with Compose.

```sh
docker compose up -d --build
docker compose exec backend python -m app.bootstrap
```

Open http://localhost:8080 and sign in with the administrator created interactively.
Data persists in the inventory_data volume. Do not delete that volume unless you intend to erase inventory.

This configuration binds to localhost only. Public deployment requires HTTPS, login rate limiting, backups, security review and production configuration. Docker builds have not yet been verified.

## Optional public hosting

Use a Linux host with Docker, a DNS name pointing to the host, and inbound TCP ports 80/443. Set AEVYRON_DOMAIN to your real domain and run:

```bash
export AEVYRON_DOMAIN=inventory.example.com
docker compose -f compose.yaml -f compose.public.yaml up -d --build
```

Caddy handles HTTPS when DNS and certificate issuance are available. Bootstrap a unique administrator password. Do not publish administrator credentials. Before exposing the application, implement login rate limits, verify access controls, configure backups and review security. The public configuration is a deployment template, not a hosted service.
