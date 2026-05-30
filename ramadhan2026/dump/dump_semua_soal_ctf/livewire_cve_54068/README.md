# Livewire CVE-2025-54068 RCE CTF Lab

This project is an intentionally vulnerable CTF lab that demonstrates `CVE-2025-54068` using `livewire/livewire v3.6.3`.

## Flag

`/app/flag.txt` contains:

`RAMADHANCTF{fizi_nyinyir_mail_panik_jarjit_ngelawak_meimei_tenang_dan_akhirnya_snapshot_jebol}`

## Run on Port 446

```bash
cd /root/livewire_cve_54068
docker compose up -d
```

Challenge URL:

`http://127.0.0.1:446`

## Stop

```bash
cd /root/livewire_cve_54068
docker compose down
```

## Exploit

Use the provided exploit script:

```bash
cd /root/livewire_cve_54068
./exploit_cve_2025_54068.py
```

Expected output:

`RAMADHANCTF{fizi_nyinyir_mail_panik_jarjit_ngelawak_meimei_tenang_dan_akhirnya_snapshot_jebol}`

## Vulnerable Design

- Livewire pinned to `v3.6.3`.
- Component property `profile` is an array (`arr` synth metadata).
- `CVE-2025-54068` lets crafted nested tuples smuggle another synth key in `updates`.
- Custom synth `cmd` exposes a constrained read path for `/app/flag.txt`.
- Exploit payload updates `profile` with nested `{"s":"cmd"}` and reads `cat /app/flag.txt`.

## Runtime Isolation

- Container runs as non-root (`uid 33`).
- Source directory is mounted read-only.
- Root filesystem is read-only with tmpfs only at `/tmp`.
- `no-new-privileges` enabled and all Linux capabilities dropped.
- Restart policy is `unless-stopped`.
