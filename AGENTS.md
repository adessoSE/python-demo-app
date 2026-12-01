# AGENTS.md

## What this is

Single-file Flask app (`app.py`, template in `templates/index.html`) served by
gunicorn as `app:app`. The container is `python:3.12-slim`, runs as non-root
`appuser`, and listens on port `8000`. Static assets (the adesso logo) live in
`static/` and are copied into the image explicitly — add a `COPY` line for any
new top-level asset dir.

The app includes a simple task list stored in an external PostgreSQL database.
On startup it creates the `tasks` table automatically if it does not exist.
Database configuration is read from `DATABASE_URL`.

## Commands

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
podman run --rm -d --name python-demo-db -e POSTGRES_PASSWORD=postgres -p 5432:5432 postgres:16
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/postgres"
.venv/bin/python app.py                 # dev server on :8000
.venv/bin/gunicorn --bind 0.0.0.0:8000 app:app
podman build -t python-demo-app .       # local runtime is podman, not docker
podman run --rm -p 8000:8000 -e DATABASE_URL="postgresql://postgres:postgres@host.containers.internal:5432/postgres" python-demo-app
```

- Health check endpoint: `/healthz`.
- Task storage requires `DATABASE_URL` (for example `postgresql://user:pass@host:5432/dbname`).
- No tests, linter, formatter, or type checker are configured. Do not claim to
  run them; add the tooling and update this file if you introduce it.

## CI / publishing

- `.github/workflows/publish.yml` runs on every branch push and manual dispatch.
- Pushes `ghcr.io/adessoSE/python-demo-app:<branch>` using `GITHUB_TOKEN`
  (`packages: write`). `docker/metadata-action` lowercases the image path and
  replaces `/` in branch names with `-`.
- `APP_VERSION` build arg is set to the branch name and shown in the UI footer.
- The workflow uses Docker buildx even though local development uses podman.
