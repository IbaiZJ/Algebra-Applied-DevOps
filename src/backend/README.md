# Backend

REST API of the hospital management application, built with FastAPI and managed with [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run uvicorn app.main:app --reload
```

- Health check: http://localhost:8000/health
- API documentation: http://localhost:8000/docs
