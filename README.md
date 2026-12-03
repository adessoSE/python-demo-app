# python-demo-app

<p align="center"><img src="static/adesso-logo.png" alt="adesso" width="220"></p>

A small Python demo app: a [Flask](https://flask.palletsprojects.com/) web UI
served by gunicorn, packaged as a container image and published to the GitHub
Container Registry (GHCR).

## Run locally

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python app.py
```

Open <http://localhost:8000>. The app exposes:

- `/` – demo UI with a greeting form
- `/healthz` – JSON health endpoint

## Run in a container

```bash
podman build -t python-demo-app .   # or: docker build -t python-demo-app .
podman run --rm -p 8000:8000 python-demo-app
```

The image runs gunicorn as the non-root `appuser` on port `8000`.

## CI / image publishing

`.github/workflows/publish.yml` builds and pushes the image on every branch
push (and on manual dispatch):

```
ghcr.io/adessose/python-demo-app:<branch-name>
```

The tag is always the branch name; slashes become dashes (for example
`feature/login` → `feature-login`). The branch name is also passed as the
`APP_VERSION` build arg and shown in the UI footer.


