FROM ubuntu:22.04 AS builder

ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build
COPY src/abyss_jail.c /build/abyss_jail.c
COPY src/jailsh.c /build/jailsh.c

RUN gcc abyss_jail.c -o abyss_jail \
    -O2 -fPIE -pie -fstack-protector-all -D_FORTIFY_SOURCE=2 \
    -Wl,-z,relro,-z,now,-z,noexecstack

RUN gcc jailsh.c -o jailsh \
    -O2 -fPIE -pie -fstack-protector-all -D_FORTIFY_SOURCE=2 \
    -Wl,-z,relro,-z,now,-z,noexecstack

RUN strip jailsh

FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
    socat \
    coreutils \
    && rm -rf /var/lib/apt/lists/*

RUN useradd -m -u 1000 -s /bin/bash ctf

WORKDIR /home/ctf
COPY --from=builder /build/abyss_jail /home/ctf/abyss_jail
COPY --from=builder /build/jailsh /home/ctf/jailsh
COPY deploy/run_chall.sh /home/ctf/run_chall.sh

RUN ln -sf /tmp/.flag_ephemeral /home/ctf/flag.txt \
    && chown -R ctf:ctf /home/ctf \
    && chmod 750 /home/ctf/abyss_jail /home/ctf/jailsh /home/ctf/run_chall.sh

USER ctf
EXPOSE 342

CMD ["socat", "TCP-LISTEN:342,reuseaddr,fork,nodelay", "EXEC:/home/ctf/run_chall.sh,pty,stderr,setsid,rawer,echo=0"]
