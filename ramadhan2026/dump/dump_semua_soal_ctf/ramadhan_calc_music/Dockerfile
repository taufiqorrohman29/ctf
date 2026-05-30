FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py flag.txt entrypoint.sh ./
COPY templates ./templates
COPY static ./static

RUN chmod 755 /app/entrypoint.sh \
    && useradd -m -u 10001 ctf \
    && chown -R ctf:ctf /app

USER ctf

ENV PORT=329
ENV MIN_TEMPLATE_LENGTH=220

EXPOSE 329

ENTRYPOINT ["/app/entrypoint.sh"]
