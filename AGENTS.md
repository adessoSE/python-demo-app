# AGENTS.md

## What this is

Single-file Flask app (`app.py`, template in `templates/index.html`) served by
gunicorn as `app:app`. The container is `python:3.12-slim`, runs as non-root
`appuser`, and listens on port `8000`. No database, no build step, no JS
toolchain. Static assets (the adesso logo) live in `static/` and are copied
into the image explicitly — add a `COPY` line for any new top-level asset dir.

Prometheus metrics are exposed at `/metrics` via `prometheus-client`.
`gunicorn.conf.py` provides the multiprocess hooks; the image sets
`PROMETHEUS_MULTIPROC_DIR=/tmp/prometheus-metrics` so metrics from all workers
are aggregated. Keep the env var unset when running the Flask dev server to use
the single-process registry.

## Commands

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python app.py                 # dev server on :8000
.venv/bin/gunicorn --bind 0.0.0.0:8000 app:app            # single-process metrics
.venv/bin/gunicorn --config gunicorn.conf.py --bind 0.0.0.0:8000 app:app  # multiprocess metrics
podman build -t python-demo-app .       # local runtime is podman, not docker
podman run --rm -p 8000:8000 python-demo-app
```

- Health check endpoint: `/healthz`. Metrics endpoint: `/metrics`.
- No tests, linter, formatter, or type checker are configured. Do not claim to
  run them; add the tooling and update this file if you introduce it.

## CI / publishing

- `.github/workflows/publish.yml` runs on every branch push and manual dispatch.
- Pushes `ghcr.io/adessoSE/python-demo-app:<branch>` using `GITHUB_TOKEN`
  (`packages: write`). `docker/metadata-action` lowercases the image path and
  replaces `/` in branch names with `-`.
- `APP_VERSION` build arg is set to the branch name and shown in the UI footer.
- The workflow uses Docker buildx even though local development uses podman.
