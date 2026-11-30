FROM python:3.12-slim

ARG APP_VERSION=dev
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000 \
    APP_VERSION=${APP_VERSION} \
    PROMETHEUS_MULTIPROC_DIR=/tmp/prometheus-metrics

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .
COPY gunicorn.conf.py .
COPY templates ./templates
COPY static ./static

RUN useradd --create-home --shell /usr/sbin/nologin appuser \
    && mkdir -p "$PROMETHEUS_MULTIPROC_DIR" \
    && chown appuser:appuser "$PROMETHEUS_MULTIPROC_DIR"
USER appuser

EXPOSE 8000

CMD exec gunicorn --config gunicorn.conf.py --bind 0.0.0.0:${PORT:-8000} --workers 2 --threads 4 --access-logfile - app:app
