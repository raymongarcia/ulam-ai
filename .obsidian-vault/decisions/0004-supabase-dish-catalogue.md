---
title: Dish catalogue in Supabase, built-in data as fallback
date: 2026-12-22
status: accepted
---

# ADR: Dish catalogue in Supabase, built-in data as fallback

## Context

The user asked for a database of dishes. Dishes, ingredients and prices were hard-coded in `src/data/`, so every change needed a code edit and a deploy, and prices had no history. The user also asked to add Knorr Philippines' recipes; copying them was declined (copyrighted text and photos), and the user chose original write-ups of popular dishes instead. The Knorr site could not be fetched (the fetch tool refused the domain), so 15 well-known home-cooking dishes were written from scratch.

## Decision

- **Supabase (Postgres)** holds the catalogue: `ingredients`, `prices` (full history; the `current_prices` view gives the latest per ingredient), `dishes` (steps and tips as `text[]`), `dish_ingredients`, `dish_tags`. Schema in `supabase/migrations/`.
- **Read-only to the public.** Row level security allows `select` to `anon`/`authenticated` and nothing else. Editing happens in the Supabase dashboard (service role).
- **Costs are computed, not stored.** A dish's cost is price × quantity from current prices; `cost_override` is set only for the five original dishes, whose quantities use kitchen units.
- **The browser reads it directly** with supabase-js and the anon key (`src/lib/db/supabase.ts`): five plain table reads, joined in `rowsToCatalogue` (`src/lib/db/rows.ts`). No retries and an 8-second limit, then fallback.
- **Built-in data stays** as the fallback and as the seed source: `npm run db:seed` writes `supabase/seed.sql` from `src/data/`. Screens read through `useCatalogue()` (`CatalogueProvider.tsx`) and never import `src/data/` directly.
- **Tested against real Postgres** with PGlite in `src/lib/db/database.test.ts`: the migration and seed run, reading back equals the built-in catalogue exactly, newer prices reprice dishes, anon cannot write, bad data is rejected, and `seed.sql` is up to date.

## Consequences

- The user must create the Supabase project, run the two SQL files and add `.env.local` (`docs/database.md`). Until then the app runs on built-in data.
- `NEXT_PUBLIC_` values are inlined at build time, so changing the database URL needs a rebuild.
- Re-running `seed.sql` replaces the whole catalogue. Once the dashboard becomes the place to edit, stop re-seeding.
- User data (likes, Saved, Listahan, taste) is still per browser; moving it needs Supabase Auth. Then `user_events` can feed collaborative recommendations (ADR 0003).
- A Supabase response is capped at 1,000 rows per request by default; `dish_ingredients` is about 350 rows. Past roughly 140 dishes, the loader will need paging.
