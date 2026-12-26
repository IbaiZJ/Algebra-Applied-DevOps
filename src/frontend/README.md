# Frontend

Web interface of the hospital management application, built with Next.js.

The browser never calls the API. The Next.js server does it, and keeps the session token in a cookie that the JavaScript of the page cannot read.

## Run it

The complete application starts from the root of the repository with `docker compose up --build`. Then create one demo account per role (`reception`, `doctor` and `admin`) with the password that you choose:

```bash
docker compose run --rm --env DEMO_PASSWORD=<password> --entrypoint python backend -m app.seed
```

To work on the frontend, start the API on port 8000 and run:

```bash
bun install
COOKIE_SECURE=false bun run dev
```

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `API_URL` | `http://localhost:8000` | Address of the API, as seen from the Next.js server. |
| `COOKIE_SECURE` | `true` | Set it to `false` only in a local environment without HTTPS. |

## Checks

```bash
bun run lint
bunx next typegen
bunx tsc --noEmit
```

The browser tests use the complete application, already running and with the demo accounts:

```bash
bunx playwright install chromium   # only the first time
DEMO_PASSWORD=<password> bun run test:e2e
```
