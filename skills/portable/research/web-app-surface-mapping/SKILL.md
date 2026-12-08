---
name: web-app-surface-mapping
description: Use when mapping a web app without login. Enumerate routes.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [research, recon, nextjs, vercel, competitive-analysis, security]
    related_skills: [blocked-page-recovery, dogfood, codebase-inspection]
---

# Web app surface mapping

Reconstruct what a web application contains — its pages, API endpoints, auth stack,
scheduled jobs, framework — from the outside, using only unauthenticated GET requests.
Works even when every page redirects to a login wall.

## When to Use

- A dashboard or app is behind a login wall and the user wants to know what it does.
- Competitive teardown: what has a rival actually built, versus what the marketing says.
- Vendor diligence before signing, or mapping an internal tool before access is granted.
- Auditing the user's own app for routes or API endpoints that shouldn't be reachable.

Do **not** use when access is obtainable — ask for repo access or a signed-in browser
session first. This method is a bridge to real access, never a substitute.

## Before starting

Ask which applies. Do not skip this.

- **Own/employer's app** — fine, and the most valuable use.
- **Public surface of a company you have no relationship with** — defensible; stay read-only,
  keep volume low.
- **A vendor or partner under contract** — ask them first. Contracts often prohibit probing.
- **Anything needing credentials, or any non-GET that changes state** — stop. Never guess
  passwords, never POST payloads to someone else's endpoints.

This generates hundreds of 404s from one IP and is visible in their logs. Say so to the user
before running a large wordlist against a third party.

## Step 1 — fingerprint the stack

```bash
curl -sS -o page.html -D headers.txt -L https://target/
grep -iE '^(server|x-powered-by|x-matched-path|x-vercel|location|link)' headers.txt
```

- `x-powered-by: Next.js` + `server: Vercel` → step 2 works.
- `x-vercel-id: bom1::sin1::…` → deployment region.
- `link:` preload headers leak CSS/font/chunk filenames.
- Also check `/robots.txt`, `/sitemap.xml`, `/manifest.json`.

## Step 2 — route enumeration via `x-matched-path` (Vercel/Next.js)

Vercel returns `x-matched-path` naming the route that handled the request **even on a 307
redirect to /login**. Non-existent routes return `x-matched-path: /404`. That difference is
the oracle.

```bash
cat > probe.sh <<'EOF'
#!/bin/bash
p="$1"
r=$(curl -sS --max-time 10 -o /dev/null -D - -w '%{http_code}' "https://TARGET$p" 2>/dev/null | tr -d '\r')
code=$(echo "$r" | tail -1)
mp=$(echo "$r" | grep -i '^x-matched-path:' | sed 's/.*: //')
[ "$mp" != "/404" ] && [ -n "$mp" ] && echo "$code $p -> $mp"
exit 0
EOF
chmod +x probe.sh
tr ' ' '\n' < words.txt | grep -v '^$' | sed 's|^|/|' | xargs -P 12 -n1 ./probe.sh | sort -u
```

Run it three times: bare words (`/alerts`), `/api/<word>`, and `/api/cron/<word>`,
`/api/webhooks/<word>`.

Reading the output:
- `-> /templates/[groupId]` — a dynamic route. The **parameter name** is free information:
  `[groupId]` means records are grouped, not flat.
- `-> /api/auth/[...all]` — a catch-all. `[...all]` is the better-auth convention;
  `[...nextauth]` is NextAuth.
- `401` on `/api/cron/*` — a scheduled job protected by a shared secret. Confirms it exists.
- `405` — the route exists but rejects GET (usually POST-only, e.g. a webhook receiver).

## Step 3 — allowed methods

```bash
curl -sS -X OPTIONS -o /dev/null -D - https://target/api/media | grep -i '^allow'
```

`allow: OPTIONS, POST` on `/api/media` → upload endpoint. `allow: GET, HEAD, OPTIONS` →
read API backing a screen. Never actually send the POST to a third party.

## Step 4 — fingerprint the auth library

Health/metadata endpoints that answer without a session:

| Response | Library |
|---|---|
| `GET /api/auth/ok` → `{"ok":true}` | better-auth |
| `GET /api/auth/get-session` → `null` | better-auth |
| `GET /api/auth/providers` → JSON of providers | NextAuth |
| `GET /api/auth/csrf` → `{"csrfToken":…}` | NextAuth |
| `/.well-known/openid-configuration` | an OIDC provider |

## Step 5 — read the JS bundles

Collect chunk URLs from the HTML, download, then grep. Minification preserves string
literals, so API paths, env var names, feature flags and UI copy survive.

```bash
grep -o '/_next/static/[A-Za-z0-9_./-]*\.js' page.html | sort -u
# then, over the downloaded files:
grep -ho '"/api/[A-Za-z0-9_/?=&.-]*"' js/*.js | sort -u
grep -ho 'https://[a-z0-9.-]*\.\(supabase\|firebaseio\|amazonaws\|sentry\)\.[a-z]*' js/*.js | sort -u
grep -ho '"[A-Za-z /_-]\{4,40\}"' js/*.js | sort -u | grep -iE '<domain terms>'
```

Also try `<chunk>.js.map` — a 200 means full original source. Usually 403 on Vercel.

## Step 6 — React Server Component payload

Next.js App Router embeds a flight payload in the HTML. It contains the component tree,
metadata and sometimes server-fetched data.

```python
import re
parts = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)', open('page.html').read(), re.S)
print(''.join(parts).encode().decode('unicode_escape', errors='replace'))
```

The `<meta name="description">` is often the clearest statement of what the product does —
read it before anything else.

## Step 7 — the CSS

A Tailwind build only emits classes actually used. Custom component classes (`.btn-danger`,
`.badge`, `.pill`) reveal the UI vocabulary and therefore the screens.

## Wordlist

Keep `references/wordlist.txt` next to this skill and extend it with domain terms for the
target (for a fintech: kyc, loans, emi, disbursal, repayments, mandates).

## What this does and doesn't prove

- Route names are **suggestive, not evidence**. `/api/cron/flows` proves an endpoint exists,
  not that the feature works or ships.
- You get structure, never content, data or logic.
- A missing route proves nothing — it may be behind a different host or a rewrite.

State conclusions as "the deployment exposes X", not "the product does X".

## Lessons

- Probe `x-matched-path` rather than status codes: a login redirect (307) and a real page
  both hide behind the same status, but the header distinguishes them.
- Run the three prefixes (`/`, `/api/`, `/api/cron/`) as separate passes — top-level and API
  namespaces rarely share vocabulary.
- Batch with `xargs -P 12`; serial probing of a 200-word list takes minutes instead of
  seconds.
- When a repo or dashboard later becomes available, go read it — this method is a bridge to
  real access, never a substitute. Correct earlier inferences explicitly rather than leaving
  them standing.
