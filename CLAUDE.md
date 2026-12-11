# Notes for Claude

- The DOP website lives in `docs/` and is deployed as the Cloudflare Worker `dop-site` (see `tools/build_worker.py`).
- Before changing the site, its build, Cloudflare or Supabase settings, read `SECURITY.md` and keep every rule in it. The build stops if `tools/security_check.mjs` fails; never weaken or skip that check to get a build through.
- The user writes in Persian; answer in Persian.
