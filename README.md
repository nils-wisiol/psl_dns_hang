# PSL DNS minimal repro

This is a minimal reproduction for PSL DNS lookups using `psl_dns`. It runs 1000 randomized domain lookups and guards against hangs.

## Run locally

```bash
python3 psl_dns_minrepro.py --resolver 8.8.8.8 --timeout 0.5 --guard 2.0 --count 1000 --suffix test
```

## CI

GitHub Actions runs the same command on every push / PR.
