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

## Versions of the images

Compose builds `hospital-backend:local` and `hospital-frontend:local`. To give them a version, set the variable `VERSION`. It is used in the tag and in the label of both images:

```bash
VERSION=0.2.0 docker compose build                       # Bash
$env:VERSION = "0.2.0"; docker compose build             # PowerShell
```

In PowerShell the variable stays until `Remove-Item Env:VERSION`.

Check the user and the labels of an image:

```bash
docker run --rm --entrypoint id hospital-backend:local
docker image inspect hospital-backend:local --format "{{json .Config.Labels}}"
```

## Published images

The [ci workflow](../.github/workflows/ci.yml) publishes the images in GHCR after all the tests pass. They are the same images that were tested, not a second build. Pull requests never publish.

| Image | Address |
|-------|---------|
| API | `ghcr.io/ibaizj/algebra-applied-devops/hospital-backend` |
| Web interface | `ghcr.io/ibaizj/algebra-applied-devops/hospital-frontend` |

| Event | Tags | Can the tag move? |
|-------|------|-------------------|
| Merge into `main` | Full commit SHA and `main` | `main` moves to the newest commit |
| Git tag `v0.2.0` | Full commit SHA and `0.2.0` | `0.2.0` always means the same release |

The commit SHA in the tag shows which source code an image was built from.

## Structure of the Dockerfiles

Both have two stages. The first one contains the build tools, and the second one receives only the result.

| Image | Stage | What it does |
|-------|-------|--------------|
| Backend | `build` | Installs the locked dependencies from `uv.lock` in a virtual environment and adds the source code |
| Backend | `final` | Copies the virtual environment and the code; runs Uvicorn as the user `app` |
| Frontend | `build` | Installs the locked dependencies from `bun.lock` and compiles the application with `next build` |
| Frontend | `final` | Copies the standalone output of Next.js and the static files; runs Node.js as the user `node` |

Decisions that apply to both:

- **Dependency files are copied before the source code**, so a code change does not reinstall the dependencies.
- **`.dockerignore`** keeps local dependencies, build output, `.git` and `.env` files out of the build context.
- **The containers do not run as root**, which limits the damage if the application is compromised.
- **`ENTRYPOINT` uses the exec form**, so the application receives the stop signal directly and shuts down cleanly.
- **`org.opencontainers.image.*` labels** record the title, version, source repository and license.

## Base images

| Image | Base | Why |
|-------|------|-----|
| Backend | `python:3.15-slim` | Same Python version as `.python-version`. The slim variant is much smaller than the full one, and being based on Debian it can use the precompiled Python packages. |
| Frontend | `node:24-slim` | Next.js runs on Node.js in production. Bun is only used to install and build, in the version set in `package.json`. |

The tags fix the minor version of Python and the major version of Node.js, so a rebuild still receives security updates. uv and Bun are pinned to an exact version.

## Image size

Version 0.1.0, measured with `docker images` on Docker Desktop (Windows):

| Image | Disk usage | Content size |
|-------|------------|--------------|
| `hospital-backend:0.1.0` | 210 MB | 50.5 MB |
| `hospital-frontend:0.1.0` | 381 MB | 92.9 MB |

Content size is the compressed size, which is what a registry stores and transfers. Disk usage also includes the unpacked layers on the local machine.
