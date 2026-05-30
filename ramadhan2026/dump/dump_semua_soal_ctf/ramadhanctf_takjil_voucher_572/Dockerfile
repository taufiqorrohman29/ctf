FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_HOST=0.0.0.0 \
    APP_PORT=572 \
    DB_PATH=/app/data/takjil_voucher.db

RUN mkdir -p /app/data

COPY app/ /app/

EXPOSE 572

CMD ["/app/entrypoint.sh"]
