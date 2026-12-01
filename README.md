# python-demo-app

<p align="center"><img src="static/adesso-logo.png" alt="adesso" width="220"></p>

A small Python demo app: a [Flask](https://flask.palletsprojects.com/) web UI
served by gunicorn, packaged as a container image and published to the GitHub
Container Registry (GHCR). It includes a simple task list stored in an external
PostgreSQL database.

## Run locally

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
podman run --rm -d --name python-demo-db -e POSTGRES_PASSWORD=postgres -p 5432:5432 postgres:16
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/postgres"
.venv/bin/python app.py
```

Open <http://localhost:8000>. The app exposes:

- `/` – demo UI with a greeting form and task list
- `/healthz` – JSON health endpoint

## Run in a container

```bash
podman build -t python-demo-app .   # or: docker build -t python-demo-app .
podman run --rm -p 8000:8000 \
  -e DATABASE_URL="postgresql://postgres:postgres@host.containers.internal:5432/postgres" \
  python-demo-app
```

The image runs gunicorn as the non-root `appuser` on port `8000`. Task data is
stored in the PostgreSQL database configured by `DATABASE_URL`; the `tasks`
table is created automatically on startup if it does not exist.

## CI / image publishing

`.github/workflows/publish.yml` builds and pushes the image on every branch
push (and on manual dispatch):

```
ghcr.io/adessose/python-demo-app:<branch-name>
```

The tag is always the branch name; slashes become dashes (for example
`feature/login` → `feature-login`). The branch name is also passed as the
`APP_VERSION` build arg and shown in the UI footer.
