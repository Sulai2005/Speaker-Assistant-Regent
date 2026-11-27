# Docker Guide

## Start with One Command (Zero Keys)

```bash
cd regent
docker compose up --build
```

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000/health

## Notes

- No `.env` file is required. `docker-compose.yml` sets `DEMO_MODE=true` by default and loads `.env` only if present (`required: false`).
- Never commit `.env` with real API keys.
