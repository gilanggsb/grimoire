# Kedai

Orders API and web dashboard for Kedai, a shop platform. The mobile app lives in its own repository.

- API: Python 3.12, FastAPI, SQLAlchemy Core, PostgreSQL 16 (`app/`, `migrations/`).
- Web dashboard: React and TypeScript (`web/`), deployed with the API.
- Contract for every client: `openapi.yaml`.

## Run

```sh
pip install -r requirements.txt -r requirements-dev.txt
docker compose -f docker-compose.test.yml up -d   # local Postgres for integration tests
uvicorn app.main:app --reload
```

See `docs/testing.md` for the test suites, `docs/slo.md` for performance targets, and `docs/clients.md` for who calls the API.
