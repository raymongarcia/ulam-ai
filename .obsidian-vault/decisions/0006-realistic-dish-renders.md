---
title: Realistic renders replace drawings, dish by dish
date: 2026-12-26
status: accepted
---

# ADR: Realistic renders replace drawings, dish by dish

## Context

The user asked for realistic illustrations of ulam, with believable physics and atmosphere, and then for them to be added to the app. Modelling a dish takes real work, so they were added in stages.

## Decision

- Realistic pictures are 3D scenes modelled in code and rendered with Blender: `scripts/render-dishes/` (see its README). They are not photos and not AI-generated images.
- A render is saved as `public/dish-renders/<dish id>.jpg` (1080x1080 or 1200x1200) and its id is added to `src/data/dish-renders.json`.
- `dishArt()` prefers the render and falls back to the drawing from ADR 0005. Every built-in dish keeps its drawing, so a render can be withdrawn by removing its id.
- The Planner shows the same picture as the feed, in full colour, through `RecipePhoto.tsx`. It no longer uses the stock photo links in `dishes.ts`; an image link is used only for a dish that exists solely in the database.
- On feed cards a render fills the free space and is cropped (`object-fit: cover`); a drawing is still shown whole.

- Surfaces follow real food, after the user found the first set too shiny and smooth (2026-12-26): `weather()` in `kit.py` adds pores, fibre, blotches and patchy wetness to every food material. Ingredients are built the way they really are: knife-cut faces, carrot cores, muscle grain, rind on one side, garlic and oil in sauces. Only tableware, caramel, yolk and milk stay glossy.
- Meat, poultry, fish and shrimp must look firm and moist (user feedback, 2026-12-26). They take the `FIRM` branch of `weather()`: tight shallow grain and an even satin film. Loose or deep texture on them reads as fluff. Whole shrimp are modelled from their real anatomy in `shrimp.py`.
- No photographs are used. Copyright-free close-ups of these ingredients were searched for and too few were usable.

## Consequences

- All 46 built-in dishes have a render (2026-12-26). A new built-in dish needs both a drawing and a render, or the tests fail.
- Keep the food near the centre of a render: wide screens crop the top and bottom.
- `src/lib/dishArt.test.ts` checks that the id list matches the files on disk.
- Making a render needs Blender and a GPU; running or building the app does not.
