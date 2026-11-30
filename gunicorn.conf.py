"""Gunicorn hooks for multi-process Prometheus metrics."""

import os
from pathlib import Path

from prometheus_client import multiprocess


def on_starting(server):
    """Discard metric files left behind by a previous run."""
    directory = os.environ.get("PROMETHEUS_MULTIPROC_DIR")
    if not directory:
        return
    for path in Path(directory).glob("*.db"):
        path.unlink(missing_ok=True)


def child_exit(server, worker):
    """Mark a worker's metrics as dead so they are no longer reported."""
    if os.environ.get("PROMETHEUS_MULTIPROC_DIR"):
        multiprocess.mark_process_dead(worker.pid)
