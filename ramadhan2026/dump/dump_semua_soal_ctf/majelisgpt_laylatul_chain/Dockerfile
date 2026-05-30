FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY *.py ./
COPY flag.txt ./
COPY entrypoint.sh ./
COPY templates ./templates
COPY static ./static
COPY storage ./storage

RUN chmod 755 /app/entrypoint.sh \
    && useradd -m -u 10001 ctf \
    && chown -R ctf:ctf /app

USER ctf

ENV PUBLIC_PORT=567
ENV INTERNAL_PORT=9000

EXPOSE 567

ENTRYPOINT ["/app/entrypoint.sh"]
