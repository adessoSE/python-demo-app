"""Minimal Flask demo app served by gunicorn in the container."""

import os
import socket
import time

from flask import Flask, Response, g, render_template, request
from prometheus_client import (
    CONTENT_TYPE_LATEST,
    REGISTRY,
    CollectorRegistry,
    Counter,
    Gauge,
    Histogram,
    generate_latest,
)
from prometheus_client.multiprocess import MultiProcessCollector

app = Flask(__name__)

APP_VERSION = os.environ.get("APP_VERSION", "dev")
HOSTNAME = socket.gethostname()

REQUESTS = Counter(
    "http_requests_total",
    "Total number of HTTP requests.",
    ["method", "endpoint", "status"],
)
REQUEST_DURATION = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration in seconds.",
    ["method", "endpoint"],
)
APP_INFO = Gauge(
    "python_demo_app_info",
    "Build information for the demo app.",
    ["version", "hostname"],
    multiprocess_mode="livemax",
)
APP_INFO.labels(version=APP_VERSION, hostname=HOSTNAME).set(1)


def _metrics_registry():
    """Return a registry that aggregates metrics across gunicorn workers."""
    if os.environ.get("PROMETHEUS_MULTIPROC_DIR"):
        registry = CollectorRegistry()
        MultiProcessCollector(registry)
        return registry
    return REGISTRY


METRICS_REGISTRY = _metrics_registry()


@app.before_request
def _start_request_timer():
    g.request_started_at = time.perf_counter()


@app.after_request
def _record_request_metrics(response):
    started = g.pop("request_started_at", None)
    if started is None or request.path == "/metrics":
        return response

    endpoint = request.url_rule.rule if request.url_rule else "unmatched"
    REQUESTS.labels(request.method, endpoint, response.status_code).inc()
    REQUEST_DURATION.labels(request.method, endpoint).observe(
        time.perf_counter() - started
    )
    return response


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


@app.get("/metrics")
def metrics():
    return Response(
        generate_latest(METRICS_REGISTRY),
        headers={"Content-Type": CONTENT_TYPE_LATEST},
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "8000")), debug=True)
