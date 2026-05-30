FROM debian:bookworm-slim

RUN useradd -m -s /bin/sh ctf
WORKDIR /home/ctf

COPY imsak_blindpwn /home/ctf/imsak_blindpwn
COPY dist/libc.so.6 /home/ctf/libc.so.6
COPY dist/ld-linux-x86-64.so.2 /home/ctf/ld-linux-x86-64.so.2
COPY flag.txt /home/ctf/flag.txt
COPY start.sh /home/ctf/start.sh

RUN chown root:ctf /home/ctf/imsak_blindpwn /home/ctf/libc.so.6 /home/ctf/ld-linux-x86-64.so.2 /home/ctf/flag.txt /home/ctf/start.sh && \
    chmod 750 /home/ctf/imsak_blindpwn /home/ctf/start.sh /home/ctf/ld-linux-x86-64.so.2 && \
    chmod 440 /home/ctf/libc.so.6 && \
    chmod 440 /home/ctf/flag.txt

USER ctf
ENV PORT=214
EXPOSE 214

CMD ["/home/ctf/start.sh"]
