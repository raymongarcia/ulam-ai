---
title: Dish illustrations are SVGs drawn by a script
date: 2026-12-23
status: accepted
---

# ADR: Dish illustrations are SVGs drawn by a script

## Context

Dishes had no pictures on the feed cards. The user asked for AI illustrations. No photo-style image generator was available, so four SVG samples were drawn in code; the user approved the style for all dishes.

## Decision

- `scripts/draw-dishes.mjs` (`npm run dishes:draw`) draws every dish from a shared kit of ingredients and tableware into `public/dishes/<dish id>.svg`, and writes the list of drawn ids to `src/data/dish-art.json`. Do not edit those outputs by hand.
- `src/lib/dishArt.ts` maps a dish id to its drawing; `DishArt.tsx` shows it in the feed, the recipe dialog, Saved and Listahan. A dish without a drawing keeps the text-only card.
- The database is unchanged: drawings are matched by dish id, not stored in `image_url`.
- On cards with a drawing the dish name is smaller, and tags are hidden on short screens, so the drawing has room.

## Consequences

- A new built-in dish needs a drawing: `src/lib/dishArt.test.ts` fails without one.
- A dish added only in the database has no picture until one is drawn and deployed.
- Drawings are stylised, not photos. The Planner still shows the photos of the five original dishes.
