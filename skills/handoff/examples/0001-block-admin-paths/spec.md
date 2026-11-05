---
id: 0001
title: Block admin and pairing paths on the public gateway
status: draft
round: 0
created: 2026-11-12
branch: handoff/0001-block-admin-paths
base: c6a0f68
implementer:
domains: security, infrastructure
---

# Block admin and pairing paths on the public gateway

## Goal

Nobody reaching the public gateway, with or without a valid token, can reach the upstream app's
`/admin` dashboard or its unauthenticated `/kodi/...` pairing endpoints. Everything else a token
holder uses keeps working.

## Context

- The gateway is an nginx config rendered by `src/app/gateway.py` (`render_nginx_conf`). Valid
  tokens are proxied by the `location ~ "^/comet/(?<token>...)(?<uri>/.*)$"` block, which forwards
  any path after the token.
- An earlier fix removed `/admin` from the unauthenticated allowlist only; review showed
  `/comet/<token>/admin` still reached the upstream.
- The upstream (Starlette) decodes percent-encoding before routing, so `/%61dmin` routes to `/admin`.
  nginx's `$uri` and named location captures are also decoded and normalized (`..`, `//`).
- `/kodi/get_manifest/{code}` returns a stored config, which can include a third-party API key, to
  anyone with a 6-16 character code.

## Invariants

- INV-1: No request through the gateway reaches an upstream route under `/admin` or `/kodi`.
- INV-2: Requests that do not resolve to those routes are proxied exactly as before, including raw
  percent-encoding and query strings.
- INV-3: The access log never records a token or a config blob, whatever the request line looks like.

## Decisions

- Block with `403`; no opt-in flag. Operators reach `/admin` on the app's direct LAN port.
- Match on the decoded, normalized path (the location capture), not on `$request_uri`.
- Keep forwarding the raw path (`$request_uri`-derived) upstream so `%20` and `%2F` survive.
- Kodi pairing through the gateway is unsupported; document it, do not route it.

## Scope

- **Change:** `src/app/gateway.py`, `tests/test_gateway.py`, `docs/gateway.md`.
- **Do not touch:** generated files under `.state/`, the running container, `docker-compose.yml`.
- **Out of scope:** rate limits, token format, the configure page.

## Acceptance cases

| ID | Kind | Given / input | Expected |
| :-- | :-- | :-- | :-- |
| AC-1 | normal | `GET /comet/<valid>/manifest.json` | 200 from upstream; upstream sees `/manifest.json` |
| AC-2 | normal | `GET /comet/<valid>/playback/a/x%20y.mkv?t=1` | upstream sees `/playback/a/x%20y.mkv?t=1` exactly |
| AC-3 | adversarial | `/comet/<valid>/admin`, `/admin/login`, `ADMIN` | 403, upstream never called |
| AC-4 | adversarial | `/comet/<valid>/%61dmin/`, `//admin`, `x/../admin`, `configure/../admin` | 403 |
| AC-5 | adversarial | `/comet/<valid>/kodi/get_manifest/123456`, `/comet/<valid>/%6bodi/x` | 403 |
| AC-6 | regression | `/comet/<valid>/administrator`, `/comet/<valid>/kodiak` | proxied (anchor is exact) |
| AC-7 | adversarial | top-level `/admin`, `/kodi/x` | 403 |
| AC-8 | adversarial | `/configure/../comet/<valid>/<cfg>/manifest.json`, encoded `..%2F`, full URL in the request line, HTTP/0.9 | access log contains neither the token nor `<cfg>` |
| AC-9 | regression | `X-Forwarded-Prefix` on proxied requests | still `/comet/<valid>` |

## Verification

```sh
# unit: rendered config contains the rules
uv run pytest -q tests/test_gateway.py
# real parser: the rendered config is valid nginx
docker run --rm -v "$PWD/.out:/etc/nginx/g:ro" nginx:1.31.8-alpine nginx -t -c /etc/nginx/g/nginx.conf
# real behaviour: throwaway nginx + echo upstream, request matrix AC-1..AC-9
./scripts/gateway-matrix.sh
```

## Implementer contract

1. Work only on branch `handoff/0001-block-admin-paths`, in a separate worktree created from
   `c6a0f68`. Never edit a checkout that is deployed or in use.
2. Change only what **Scope** allows. Do not deploy, restart services, push, or publish anything.
3. Make every acceptance case pass and run every **Verification** command.
4. Append a round to `report.md` next to this file: every acceptance case with `pass`, `fail`,
   `mock-only` or `not-run` and the command and output that show it; deviations from this spec;
   what you could not verify; questions.
5. Never report a case as passing without that evidence.
6. If a Decision looks wrong or this spec contradicts the code, stop and say so under Questions
   instead of improvising. Do not edit this spec except its `status` and `round`.
7. When done, set `status: in-review`.
