FROM python:3.11-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends socat \
    && rm -rf /var/lib/apt/lists/*

RUN useradd -m -u 1000 ctf

WORKDIR /app

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY src /app/src
COPY entrypoint.sh /entrypoint.sh

RUN chmod 0555 /entrypoint.sh \
    && chown -R ctf:ctf /app

USER ctf

ENV PYTHONUNBUFFERED=1
ENV PORT=531
ENV TAIL_BITS=40
ENV MAX_SIGN=30
ENV INSTANCE_SEED=ramadhanctf-sahur-signer-v1
ENV FLAG=RAMADHANCTF{sahur_signer_nonce_bocor_lattice_jebol}

EXPOSE 531

ENTRYPOINT ["/entrypoint.sh"]
