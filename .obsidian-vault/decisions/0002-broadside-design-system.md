---
title: Broadside design system for the planner
date: 2026-12-14
status: accepted
---

# ADR: Broadside design system for the planner

## Context

The first version of `src/app/page.tsx` used stock Tailwind colours (amber, slate, emerald, sky, violet), Geist with an Arial override, frosted-glass panels, cards inside cards and small all-caps labels. It looked generated, and it had no visible keyboard focus. The user asked for an overall design improvement, keeping every feature.

## Decision

Redesign with Hallmark's Broadside theme, scoped as an app screen. It looks like a printed palengke price board: buff paper, near-black ink, one vermilion accent, square corners, ink rules.

- Tokens live in `src/app/tokens.css`; shared base rules in `src/app/base.css`; page styles in `src/app/globals.css` under the Hallmark stamp.
- Faces: Six Caps (wordmark, the top match figure), Bevan (section heads), Archivo Narrow (everything read), loaded with `next/font/google` in `layout.tsx`.
- Colour only through tokens; vermilion marks state (top match, favorites, focus, the budget warning) and nothing else.
- Recipe photos print in ink (duotone) inside framed slots.

## Consequences

- New UI should use the tokens and the classes in `globals.css`, not Tailwind palette utilities. Tailwind stays imported but the page no longer depends on its colour classes.
- Real photos of each dish should replace the current Unsplash links, which may not show the actual dishes.
- Loading and error states have no logic yet; add them when data becomes remote.
