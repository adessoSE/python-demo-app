"""Minimal Flask demo app served by gunicorn in the container."""

import os
import socket
import time

import psycopg
from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)

APP_VERSION = os.environ.get("APP_VERSION", "dev")
HOSTNAME = socket.gethostname()
DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()


def get_db_connection():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is not configured")
    return psycopg.connect(DATABASE_URL, autocommit=True)


def init_db():
    if not DATABASE_URL:
        app.logger.warning("DATABASE_URL not set; task storage disabled")
        return

    last_error = None
    for attempt in range(10):
        try:
            with get_db_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        CREATE TABLE IF NOT EXISTS tasks (
                            id SERIAL PRIMARY KEY,
                            title TEXT NOT NULL,
                            done BOOLEAN NOT NULL DEFAULT FALSE,
                            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                        )
                        """
                    )
            app.logger.info("Database schema ready")
            return
        except Exception as exc:  # noqa: BLE001 - startup should retry on any DB error
            last_error = exc
            app.logger.warning(
                "Database init attempt %s/10 failed: %s", attempt + 1, exc
            )
            time.sleep(2)

    raise RuntimeError(f"Could not initialize database: {last_error}") from last_error


def fetch_tasks():
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, title, done, created_at FROM tasks ORDER BY created_at DESC, id DESC"
            )
            rows = cur.fetchall()
    return [
        {"id": row[0], "title": row[1], "done": row[2], "created_at": row[3]}
        for row in rows
    ]


@app.get("/")
def index():
    name = request.args.get("name", "").strip()
    greeting = f"Hello, {name}!" if name else None

    tasks = []
    db_error = None
    if DATABASE_URL:
        try:
            tasks = fetch_tasks()
        except Exception as exc:  # noqa: BLE001 - show DB issues in UI
            db_error = str(exc)
    else:
        db_error = "DATABASE_URL is not configured."

    return render_template(
        "index.html",
        greeting=greeting,
        name=name,
        version=APP_VERSION,
        hostname=HOSTNAME,
        tasks=tasks,
        db_error=db_error,
    )


@app.post("/tasks")
def add_task():
    title = request.form.get("title", "").strip()
    if title and DATABASE_URL:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("INSERT INTO tasks (title) VALUES (%s)", (title,))
    return redirect(url_for("index"))


@app.post("/tasks/<int:task_id>/toggle")
def toggle_task(task_id):
    if DATABASE_URL:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE tasks SET done = NOT done WHERE id = %s", (task_id,)
                )
    return redirect(url_for("index"))


@app.post("/tasks/<int:task_id>/delete")
def delete_task(task_id):
    if DATABASE_URL:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
    return redirect(url_for("index"))


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


init_db()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "8000")), debug=True)
