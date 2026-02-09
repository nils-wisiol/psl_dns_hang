# PSL DNS minimal repro

This is a minimal reproduction for PSL DNS lookups using `psl_dns`. It runs 1000 randomized domain lookups and guards against hangs.

## PowerDNS setup (desec-ns config)

This repo includes the PowerDNS authoritative server configuration copied from `desec-io/desec-ns` at commit `24a2ef5d57d436ada4f67bdfe5581eb475f8c1bc`.

Start PowerDNS locally:

```bash
docker compose up -d --build
```

The server binds to `127.0.0.1:53` on the host.

## Run locally

```bash
python3 psl_dns_minrepro.py --resolver 127.0.0.1 --timeout 0.5 --guard 2.0 --count 1000 --suffix test
```

## CI

GitHub Actions builds and runs the PowerDNS container, then runs the repro against `127.0.0.1` with a 2s guard.
