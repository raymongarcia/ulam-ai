---
title: Dish pictures are built from 3D scans of real food
date: 2026-12-27
status: accepted
---

# ADR: Dish pictures are built from 3D scans of real food

## Context

The user asked three times for more realistic pictures. Food modelled in code (ADR 0006) kept looking like clay, plastic or candy however much its surface was improved. Photos of the dishes were looked for and none were suitable.

## Decision

- Hero food comes from 3D scans found on Sketchfab and downloaded from the open Objaverse collection. `pieces.py` says which part of which scan becomes which piece; `harvest.py` cuts it out and closes it; `scans.py` gives it a surface; `real.py` builds the dishes.
- Only CC BY 4.0 and CC0 scans are used, because the app will earn money. `sources.json` holds title, maker, link and licence of each. The About page credits every scan that appears, from `src/data/picture-credits.json`, which `credits.py` writes from the render logs.
- The scans and pieces are not committed; `fetch_scans.py` downloads them.
- What scans badly stays modelled: noodle strands, broth, sauce, leafy greens, rice grains (over a scanned mound), and dishes with no fitting scan (leche flan, champorado, macaroni salad, ham, daing, tortang talong).
- Several scans are of other cuisines (a Japanese curry, a German kale dish, a Vietnamese roast pork). They are cut up, recoloured and combined until they show the Filipino dish.

## Consequences

- Adding or removing a scan means running `credits.py` again. A scan without credit breaks its licence.
- The pictures are still renders, and the About page says so.
- Scan photos are 1024 pixels wide, so pieces go soft when they fill the frame.
