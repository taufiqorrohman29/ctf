FROM debian:bookworm-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends socat \
    && rm -rf /var/lib/apt/lists/*

RUN useradd -m -u 1000 ctf

WORKDIR /home/ctf

COPY dist/chall /home/ctf/chall
COPY flag.txt /home/ctf/flag.txt
COPY entrypoint.sh /entrypoint.sh

RUN chmod 0555 /home/ctf/chall /entrypoint.sh \
    && chmod 0444 /home/ctf/flag.txt \
    && chown -R ctf:ctf /home/ctf

USER ctf

ENV PORT=432
EXPOSE 432

ENTRYPOINT ["/entrypoint.sh"]
