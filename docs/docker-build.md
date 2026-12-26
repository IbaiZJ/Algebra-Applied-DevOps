# Docker build

The application runs in three containers: the PostgreSQL database, the API (`src/backend`) and the web interface (`src/frontend`). Docker is the only requirement; Python, uv, Node.js and Bun are used inside the images.

## Run everything

Copy `.env.example` to `.env` and choose a password for the database. Compose does not start without it, and `.env` is never committed.

From the root of the repository:

```bash
docker compose up --build -d
docker compose ps
```

| Service | Address | Check |
|---------|---------|-------|
| Frontend | http://localhost:3000 | The home page loads |
| API | http://localhost:8000/health | Returns `{"status":"ok"}` |
| API documentation | http://localhost:8000/docs | The Swagger page loads |

The services start in order: the database, a short `migrate` container that creates or updates the tables and stops, the API and the frontend. The data is kept in the `database-data` volume; `docker compose down --volumes` deletes it. Follow the logs with `docker compose logs -f`, and stop everything with `docker compose down`.

## Build, run and tag each image

```bash
docker build -t hospital-backend:0.1.0 src/backend
docker run --rm -p 8000:8000 hospital-backend:0.1.0

docker build -t hospital-frontend:0.1.0 src/frontend
docker run --rm -p 3000:3000 hospital-frontend:0.1.0
```

For a new version, pass it as a build argument, so that the label and the tag match, and update the tags in `docker-compose.yml`:

```bash
docker build --build-arg VERSION=0.2.0 -t hospital-backend:0.2.0 src/backend
docker tag hospital-backend:0.2.0 hospital-backend:0.2
```

Check the user and the labels of an image:

```bash
docker run --rm --entrypoint id hospital-backend:0.1.0
docker image inspect hospital-backend:0.1.0 --format "{{json .Config.Labels}}"
```

## Structure of the Dockerfiles

Both have two stages. The first one contains the build tools, and the second one receives only the result.

| Image | Stage | What it does |
|-------|-------|--------------|
| Backend | `build` | Installs the locked dependencies from `uv.lock` in a virtual environment and adds the source code |
| Backend | `final` | Copies the virtual environment and the code; runs Uvicorn as the user `app` |
| Frontend | `build` | Installs the locked dependencies from `bun.lock` and compiles the application with `next build` |
| Frontend | `final` | Copies the standalone output of Next.js, the static files and `public/`; runs Node.js as the user `node` |

Decisions that apply to both:

- **Dependency files are copied before the source code**, so a code change does not reinstall the dependencies.
- **`.dockerignore`** keeps local dependencies, build output, `.git` and `.env` files out of the build context.
- **The containers do not run as root**, which limits the damage if the application is compromised.
- **`ENTRYPOINT` uses the exec form**, so the application receives the stop signal directly and shuts down cleanly.
- **`org.opencontainers.image.*` labels** record the title, version, source repository and license.

The frontend build needs internet access, because `next/font` downloads the fonts from Google.

## Base images

| Image | Base | Why |
|-------|------|-----|
| Backend | `python:3.15-slim` | Same Python version as `.python-version`. The slim variant is much smaller than the full one, and being based on Debian it can use the precompiled Python packages. |
| Frontend | `node:24-slim` | Next.js runs on Node.js in production. Bun is only used to install and build, in the version set in `package.json`. |

The tags fix the minor version of Python and the major version of Node.js, so a rebuild still receives security updates. uv and Bun are pinned to an exact version.

## Image size

Measured with `docker images` on Docker Desktop (Windows):

| Image | Disk usage | Content size |
|-------|------------|--------------|
| `hospital-backend:0.1.0` | 210 MB | 50.5 MB |
| `hospital-frontend:0.1.0` | 381 MB | 92.9 MB |

Content size is the compressed size, which is what a registry stores and transfers. Disk usage also includes the unpacked layers on the local machine.
