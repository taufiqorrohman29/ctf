# Deploy Guide

## Requirement

- Docker + Docker Compose plugin.

## Run

```bash
cd /root/abyss_jail_probset/challenge/deploy
docker compose up -d --build
```

Service akan listen di `0.0.0.0:342`.

## Test

```bash
nc 127.0.0.1 342
```

## Stop

```bash
docker compose down
```
