---
title: Swipe feed as the home screen, ranked on the device
date: 2026-12-22
status: accepted
---

# ADR: Swipe feed as the home screen, ranked on the device

## Context

The user wants the app to work like TikTok, Instagram or Facebook: swipe up past a dish you don't want, heart the ones you like so the app learns your taste, and keep dishes in two separate collections, Saved (favourites) and Listahan (dishes you plan to cook). The app has no backend, accounts or AI, and the single-page planner had grown to about 1,400 lines in `page.tsx`.

The user chose: the feed as a new home screen with the planner moved to its own tab; one dish per card; Saved and Listahan as two collections. They asked how social platforms rank posts before choosing the ranking approach, and approved the on-device version described below.

## Decision

- **Shell.** `src/app/page.tsx` loads `src/components/AnongUlamApp.tsx` with `next/dynamic` and `ssr: false`, so all state can be read from `localStorage` on first render. Bottom tabs: Para sa iyo (feed), Saved, Listahan, Planner.
- **Feed.** A vertical CSS scroll-snap list of full-height cards (`Feed.tsx`). Native swiping/scrolling moves between cards; an IntersectionObserver notices which card is on screen and how long it stayed. Cards are appended in batches of six, so the order changes as you go, not under your finger.
- **Ranking** (`src/lib/ranking.ts`, pure and unit-tested):
  - Dishes carry tags; `budget` and `quick` are derived from cost and time.
  - Signals and weights: heart +3, save +4, add to list +5, recipe opened or card viewed for 4 s+ +1, swiped past −1, swiped past in under 1.5 s −2. Undoing an action reverses its weight. Tag scores are clamped to [−20, 30].
  - Score = sum of the dish's tag scores + a season boost: full for the occasion (Noche Buena until Dec 25, Media Noche Dec 26–Jan 1), half for general handaan dishes.
  - Every fifth card comes from the lower half of the ranking ("Something new for you").
  - Dishes already hearted, saved or listed are held back for the round; when every dish has been shown, a new round starts, holding back the last six.
  - Each card says why it is shown ("Because you liked pork", "In season: Noche Buena").
- **Collections.** Saved uses the existing `ulam-favorites` key, shared with the planner's heart. Listahan (`ulam-list`) shows the dishes and builds the "Listahan ng mga bibilhin" with `src/lib/shopping.ts`: quantities summed across dishes, rounded up to what the market sells, grouped by market section, with tick boxes (`ulam-ticked`).
- **Data** moved to `src/data/ingredients.ts` and `src/data/dishes.ts` (31 dishes). Costs of newer dishes are computed from the price list.

## Consequences

- No "people like you" (collaborative filtering): that needs a server with many users' events. The signal weights and tag vocabulary are the seam where a server-side recommender can plug in later.
- Taste, likes and lists are per browser; clearing site data or switching phones loses them until there are accounts.
- The planner's own state (ingredients, budget, history) still uses its original keys and code; it was moved, not refactored.
- Vitest is the test runner (`npm test`). npm 11.1 crashes resolving Vitest's optional browser peers, so it was installed with `--legacy-peer-deps`.
