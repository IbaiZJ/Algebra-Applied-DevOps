# Backend

REST API of the hospital management application, built with FastAPI and managed with [uv](https://docs.astral.sh/uv/).

## Run it locally

Start the database with `docker compose up -d database` from the root of the repository, create `src/backend/.env` and run:

```bash
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

| Variable | Meaning |
|----------|---------|
| `DATABASE_URL` | Required. For example `postgresql+psycopg://hospital:<password>@localhost:5432/hospital` |
| `SESSION_MINUTES` | How long a login lasts. 480 by default |

Create one demo account for each role (`reception`, `doctor` and `admin`) with the password of your choice:

```bash
DEMO_PASSWORD=<password> uv run python -m app.seed
```

- Health check: http://localhost:8000/health
- API documentation: http://localhost:8000/docs

## Checks

```bash
uv run ruff format --check .
uv run ruff check .
uv run pytest tests/unit
uv run pytest tests/integration   # needs Docker running
```

The integration tests start their own temporary PostgreSQL container, so they never touch your data.

## Database changes

Edit `app/models.py`, create a migration with `uv run alembic revision --autogenerate -m "<what changes>"`, review the generated file and apply it with `uv run alembic upgrade head`.
