# CLAUDE.md — ulam-ai

## Project

**Anong Ulam?** ("What's the dish?") is a Filipino meal recommendation and budget planner for home cooks in the Philippines. The home screen is a TikTok-style swipe feed of dishes that learns the user's taste from hearts, saves and skips; Saved and Listahan collect dishes, and Listahan builds the shopping list. In the Planner tab the user picks the ingredients they have, a budget (₱), servings, meal type, prep-time limit and difficulty; the app ranks recipes by ingredient match, price or cooking time, shows the full recipe, and builds a shopping list priced with Philippine market estimates. Dishes, ingredients and prices load from a Supabase database when it is configured, with the built-in data in `src/data/` as the fallback and seed source (ADR 0004). Despite the repo name, there is no AI or backend yet; the feed's ranking runs in the browser (ADR 0003).

## Tech Stack

| Layer           | Tool |
| --------------- | ---- |
| Language        | TypeScript 5 |
| Framework       | Next.js 16.4 (App Router, Turbopack), React 19.3 |
| Styling         | Hallmark Broadside tokens (`tokens.css`), Tailwind CSS 4.3 imported, lucide-react icons, Six Caps / Bevan / Archivo Narrow |
| Database        | Supabase Postgres for the dish catalogue (read-only, RLS), schema in `supabase/`; user state in `localStorage` |
| Tests           | Vitest 4 (`npm test`): unit tests in `src/lib/`, database tests on PGlite in `src/lib/db/` |
| Lint            | ESLint 9 with `eslint-config-next` |
| Package manager | npm |

## Current State

Update this section every time you return after a break. Thirty seconds here saves five minutes of re-orientation.

Last updated: 2026-12-28 (security audit fixes, pull request previews)

### Built

- Create Next App scaffold (commit `1b47098`).
- "Anong Ulam?" single-page app in `src/app/page.tsx` (commit `b989738`):
  - Ingredient picker by category (Meat, Seafood, Vegetables, Other), search, and custom ingredients.
  - Meal planner: budget presets (₱50–₱500) or custom, servings, meal type (Breakfast/Lunch/Dinner/Merienda), prep-time limit, difficulty.
  - Recipe suggestions sorted by lowest price, highest ingredient match or fastest cook time; recipe detail with steps and tips.
  - Favorites and cooking history; shopping list ("Next purchases") with checkboxes, copy to clipboard and print.
  - Philippine market price estimates per ingredient (market name and last-updated date).
  - Persistence in `localStorage` keys `ulam-selected-ingredients`, `ulam-budget`, `ulam-favorites`, `ulam-history`.
- Broadside redesign (commit `5f3335f`, PR #1): tokens in `src/app/tokens.css`, base rules in `src/app/base.css`, page styles in `src/app/globals.css`, theme fonts in `layout.tsx` (ADR 0002). Type check, lint and `next build` pass.
- Swipe feed redesign (commit `fdb4bb7`, PR #2, ADR 0003):
  - Bottom tabs: Para sa iyo (feed), Saved, Listahan, Planner. Tab is remembered (`ulam-tab`).
  - Feed: full-height scroll-snap cards; swipe/scroll/arrow keys for next; Heart (also double-tap), Save, Listahan, Recipe buttons; each card says why it is shown.
  - On-device ranking in `src/lib/ranking.ts`: tag scores in `ulam-taste`, season boost (Noche Buena until Dec 25, Media Noche after), every 5th card exploratory, acted-on dishes held back.
  - Listahan: dishes to cook plus the generated "Listahan ng mga bibilhin" (`src/lib/shopping.ts`), grouped by market section, tick boxes, copy.
  - 31 dishes in `src/data/dishes.ts` (5 original, 8 holiday, 18 new everyday); 9 everyday staples added to the picker. The earlier Holiday handaan menu section was replaced by the feed.
  - Verified: tsc, lint, 20 unit tests, `next build`, and a headless Edge run through every tab (hearts, quick-skip penalty, feed growth, recipe dialog, ticking, reload persistence, no console errors).

- Dish database (commit `fdb4bb7`, PR #2, ADR 0004): Supabase schema `supabase/migrations/20261222000000_catalogue.sql`, generated `supabase/seed.sql` (`npm run db:seed`), loader `src/lib/db/supabase.ts`, row mapping `src/lib/db/rows.ts`, `CatalogueProvider` with fallback to built-in data. 15 new original dishes (nilaga, kaldereta, afritada, ginataang manok, Bicol express, laing, sopas, sisig, sinigang na hipon, lomi, curry, ampalaya, fried chicken, escabeche, champorado) and 9 ingredients. Verified: 25 tests incl. PGlite round trip and RLS; browser runs against a stand-in Supabase API (data loads, a DB-only price shows), with it down (fallback notice, built-in data), and with no database configured.

- Dish illustrations (branch `feat/dish-illustrations`, ADR 0005): 46 SVGs in `public/dishes/`, drawn by `scripts/draw-dishes.mjs` (`npm run dishes:draw`), shown in the feed, recipe dialog, Saved and Listahan. Verified: tsc, lint, 28 tests, `next build`, and headless Edge at 375, 390 and 1280 px wide (all 46 load, no overflow, no console errors).

- Realistic renders (ADR 0006; rebuilt from 3D scans of real food on `feat/scanned-food`, ADR 0010; the scan makers are credited on `/about` from `src/data/picture-credits.json`): all 46 dishes show their own Blender render in the feed, recipe dialog, Saved, Listahan and Planner. Files in `public/dish-renders/`, ids in `src/data/dish-renders.json`, generator in `scripts/render-dishes/` (`real.py` holds the dishes built from scans; the rest come from `menu.py`). Verified: tsc, lint of `src` and `scripts`, 38 tests, `next build`, and headless Edge (all 46 seen in the feed with the right picture; Planner cards; no console errors).
- Opening video (branch `feat/realistic-ulam`, ADR 0007): `FeedVideo.tsx` is the first feed card. Uses the real reel, 2.7 MB at 720x1280, built from the same scans as the pictures (`reel.py`); its address carries a version, because browsers keep `/reel` for a week. Its sound is mixed from CC0 recordings with librosa (`uv run scripts/render-dishes/sound.py`, ADR 0009). Verified: a 23-point headless Edge run (autoplay, tap for sound, pause off-screen, reduced motion, taste profile untouched by the video).

- Launch pack (branch `feat/launch-pack`, ADR 0008): builds as plain files; a page per dish at `/ulam/<id>` with link preview and recipe data; Share on feed cards, recipes and Listahan; installable; `/about` with privacy; sitemap and robots. Verified: tsc, lint (now clean), 54 tests, `npm run build`, and headless Edge on the built files (launch, video and Planner checks).
- Prices (same branch): meat, fish and vegetables follow averages of DA price monitoring from December 2026, approved by the user on 2026-12-26; the rest are labelled "Estimate" (`market` in `src/data/ingredients.ts`). All dish costs are calculated by `dishCost()`, which converts tbsp and cloves; no costs are typed by hand.

- Security audit fixes (branch `fix/security-audit`): dish links are looked up with `findDish()`, which ignores names that are not dishes; security headers in `public/_headers`; `wrangler` pinned in `package.json`; flagged dev packages updated (`npm audit`: 0); the database tests now fail if row level security is missing; About mentions Supabase once a database is connected. Verified: tsc, lint, 65 tests, `npm run build`, headless Edge on the built files, and the headers through `wrangler dev`.
- Repo settings (2026-12-28): `master` only takes pull requests, for admins too, with no force pushes; Dependabot alerts are on. Obsidian Git's automatic commit-and-push is off here (`autoSaveInterval: 0`): the repo is public and `master` deploys, so keep it off.

- Pull request previews (same branch): Cloudflare runs `wrangler preview` on every branch but `master`, and it needs the empty `previews` block in `wrangler.jsonc`. Without it every branch build failed. Previews answer a wrong address with a bare "Not found"; the live site shows the real 404 page. Verified: Cloudflare's own build of the branch passes, and headless Edge on the preview.

### In progress

- **PR #13** (`fix/security-audit`) is open with its check passing, waiting for the user to merge it. Merging deploys.
- **Live since 2026-12-26** on Cloudflare Workers; every merge to `master` deploys. Still to do: set `NEXT_PUBLIC_SITE_URL` (link previews need it), add the Facebook page as `CONTACT` in `src/lib/site.ts`, and try the video on an iPhone. Steps in `docs/deploy.md`.

- **Waiting on the user:** create the Supabase project, run the migration and seed, add `.env.local` (`docs/database.md`). Not yet tried against a real Supabase project.

### Broken / Blocked

### Not yet implemented or verified

- No component or end-to-end tests in the repo (the browser check was a one-off script).
- A dish added only in the database has no render until one is built in `scripts/render-dishes/real.py`.
- No "people like you" ranking; needs a backend with accounts.
- No AI recommendations, backend, database or live price data.
- `src/components/Planner.tsx` is still one ~800-line component (moved, not refactored).

## Key Decisions Made

These are settled. Do not reopen them without a good reason. ADRs live in `.obsidian-vault/decisions/`.

- AI context file lives in the vault and is imported by the root `CLAUDE.md` (ADR 0001).
- UI uses the Broadside design tokens, not Tailwind palette classes (ADR 0002).
- Swipe feed is the home screen; ranking runs on the device from tag scores (ADR 0003).
- Dish catalogue lives in Supabase, read-only to the public; `src/data/` is the fallback and seed source (ADR 0004).
- Dish illustrations are SVGs drawn by a script, matched by dish id (ADR 0005).
- Realistic Blender renders replace drawings dish by dish; the drawing stays as the fallback (ADR 0006).
- The feed opens with a short video that never affects the taste profile (ADR 0007).
- The site ships as plain files on Cloudflare Workers; no server features (ADR 0008).
- The reel's soundtrack is mixed from CC0 recordings, not synthesised (ADR 0009).
- Pictures are built from CC BY and CC0 scans of real food, and every scan is credited on `/about` (ADR 0010).
- Recipes from other sites (e.g. Knorr) are not copied; dishes are written originally.

## File Map

```
ulam-ai/
├── CLAUDE.md                     # Pointer that imports this file
├── .obsidian-vault/              # Obsidian knowledge base
│   ├── CLAUDE.md                 # ← you are here; AI context file
│   ├── 00-inbox.md               # Unprocessed notes and quick captures
│   ├── Dashboard.md              # Dataview: open bugs, open specs, recent decisions
│   ├── daily/                    # Daily notes, one file per session
│   ├── specs/                    # Feature specs before coding starts
│   ├── decisions/                # ADRs (NNNN-short-title.md) and _template-adr.md
│   ├── bugs/                     # Bug reports and investigation notes
│   └── retro/                    # Retrospectives and lessons learned
├── .hallmark/                    # Hallmark run records (before/after lint, log)
├── AGENTS.md                     # Next.js agent rules (managed by `next dev`)
├── src/app/
│   ├── layout.tsx                # Root layout, metadata, theme fonts (next/font)
│   ├── ulam/[id]/page.tsx        # A page per dish (link preview, recipe data)
│   ├── about/page.tsx            # About and privacy
│   ├── page.tsx                  # Loads AnongUlamApp client-only (next/dynamic, ssr: false)
│   ├── tokens.css                # Broadside design tokens (colour, type, space)
│   ├── base.css                  # Shared base rules (focus, clipping, reduced motion)
│   ├── app-shell.css             # Tabs, feed cards, recipe dialog, Saved/Listahan
│   └── globals.css               # Hallmark stamp + planner styles
├── src/components/
│   ├── AnongUlamApp.tsx          # Shell: tabs, persisted state, signals → taste profile
│   ├── Feed.tsx                  # Swipe feed (scroll-snap, dwell/skip detection, batches)
│   ├── FeedVideo.tsx             # Opening video card (index -1, before the dishes)
│   ├── RecipePhoto.tsx           # Dish picture in the Planner, in colour
│   ├── SavedView.tsx, ListView.tsx, DishRow.tsx, RecipeDialog.tsx
│   └── Planner.tsx               # The original planner screen
├── src/data/                     # Built-in catalogue: ingredients.ts, dishes.ts, catalogue.ts
├── supabase/                     # migrations/ (schema), seed.sql (generated), env.example
├── scripts/draw-dishes.mjs       # npm run dishes:draw → public/dishes/, src/data/dish-art.json
├── scripts/make-pictures.mjs     # Runs before dev/build/test → public/pictures/, public/share/ (git-ignored)
├── scripts/render-dishes/        # Blender scenes for the realistic renders and the reel (README inside)
├── scripts/seed-sql.ts           # npm run db:seed → supabase/seed.sql
├── src/lib/                      # types, catalogue, ranking, shopping (+tests), db/ (Supabase loader, rows, DB tests)
├── public/                       # Static assets: dishes/ (generated drawings), dish-renders/ (realistic renders), reel/ (opening video), scaffold SVGs
├── docs/agents/                  # Config for the mattpocock engineering skills
└── graphify-out/                 # Code knowledge graph (graphify)
```

## How to Work on This Project

1. Inspect the existing code (use the graphify graph first) and the relevant ADRs.
2. Explain the plan, and wait for approval when a decision affects architecture, data structure or scope.
3. Implement in small increments, with tests alongside each feature.
4. Run the relevant tests and report the results. Never claim a feature is complete without testing it.
5. Record new decisions as ADRs, and update **Current State** before you stop.

## Do Not

- **Do not refactor a file just because it looks cleaner.** Only touch code related to the current task.
- **Do not commit secrets** (`.env`, keys, credentials).
- **Do not write Next.js code from memory.** This is Next.js 16 with breaking changes: read the guide in `node_modules/next/dist/docs/` first (see `AGENTS.md`). Do not remove the block `next dev` writes into `AGENTS.md`.
- **Do not install Obsidian plugins that store data in a proprietary format.** Vault notes stay portable plain Markdown.
