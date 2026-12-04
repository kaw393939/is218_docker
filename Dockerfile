# syntax=docker/dockerfile:1
FROM python:3.15-alpine

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    QR_CODE_DIR=/data

WORKDIR /app
# Copy dependencies first so source edits can reuse this build layer.
COPY requirements.txt ./
RUN apk upgrade --no-cache \
    && pip install --no-cache-dir -r requirements.txt \
    && addgroup -S -g 10001 appuser \
    && adduser -S -D -H -u 10001 -G appuser appuser \
    && mkdir /data \
    && chown appuser:appuser /data

COPY main.py ./
USER 10001:10001
ENTRYPOINT ["python", "main.py"]
CMD ["--url", "https://www.njit.edu"]
