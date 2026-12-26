# Stage 1: install the dependencies with uv
FROM python:3.15-slim AS build
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /bin/uv
# Compile bytecode for a faster start, and use the Python of this image instead of downloading one
ENV UV_COMPILE_BYTECODE=1 UV_PYTHON_DOWNLOADS=0
WORKDIR /app
# Dependency files first: this layer is only rebuilt when they change
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev
COPY alembic.ini ./
COPY migrations ./migrations
COPY app ./app

# Stage 2: runtime image, without uv
FROM python:3.15-slim AS final
ARG VERSION=0.1.0
LABEL org.opencontainers.image.title="Hospital Management API" \
      org.opencontainers.image.description="REST API of the hospital management application" \
      org.opencontainers.image.version="$VERSION" \
      org.opencontainers.image.source="https://github.com/IbaiZJ/Algebra-Applied-DevOps" \
      org.opencontainers.image.licenses="MIT"
RUN useradd --system --no-create-home app
WORKDIR /app
COPY --from=build /app ./
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1
USER app
EXPOSE 8000
ENTRYPOINT ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
