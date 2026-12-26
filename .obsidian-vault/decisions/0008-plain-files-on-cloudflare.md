---
title: The app ships as plain files on Cloudflare Workers
date: 2026-12-26
status: accepted
---

# ADR: The app ships as plain files on Cloudflare Workers

## Context

The app needs a public address. The user plans to earn from it within months, and Vercel's free plan is for non-commercial use. The app runs in the browser and has no server code.

## Decision

- `output: "export"` in `next.config.ts` writes the whole site to `out/`. Cloudflare Workers serves it (`wrangler.jsonc`, `docs/deploy.md`).
- `cacheComponents` and `partialPrefetching` are off: they cannot be combined with an export, and nothing used them.
- Next cannot resize pictures without a server, so `scripts/make-pictures.mjs` makes them before dev, build and test. `src/lib/imageLoader.ts` picks one.
- Every built-in dish has a page at `/ulam/<id>` with a link preview and recipe data. The app itself stays at `/`, and `/?ulam=<id>` opens it at a recipe.

## Consequences

- Any static host works, so moving is cheap.
- No server features: no route handlers that read requests, redirects, or on-demand images. A backend would live elsewhere, as Supabase does (ADR 0004).
- A dish added only in the database has no page until the site is rebuilt with it in `src/data/`. Its shared link opens the app instead.
- Cloudflare's static files ignore requests for part of a file (checked on the live site, 2026-12-26). iPhones need that for video, so `FeedVideo.tsx` falls back to downloading the whole reel.
- `NEXT_PUBLIC_SITE_URL` must be set where the site is built, after the first deploy gives the address. Until then the build warns, and link previews do not work.
- Not confirmed by Cloudflare staff: that the free plan may be used commercially, and that it covers the 3.4 MB video.
