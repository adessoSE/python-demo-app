"""Minimal Flask demo app served by gunicorn in the container."""

import os
import socket

from flask import Flask, render_template, request

app = Flask(__name__)

APP_VERSION = os.environ.get("APP_VERSION", "dev")
HOSTNAME = socket.gethostname()


@app.get("/")
def index():
    name = request.args.get("name", "").strip()
    greeting = f"Hello, {name}!" if name else None
    return render_template(
        "index.html",
        greeting=greeting,
        name=name,
        version=APP_VERSION,
        hostname=HOSTNAME,
    )


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "8000")), debug=True)
