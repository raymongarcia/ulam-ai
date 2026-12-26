---
title: The feed opens with a short video
date: 2026-12-26
status: accepted
---

# ADR: The feed opens with a short video

## Context

A 10-second upright reel (barbecue, lumpia, adobo, sinigang) was made for social media. The user asked for it to be the first card in the feed.

## Decision

- `FeedVideo.tsx` is the first card, before dish 0. It loops without sound; a tap or the Sound button turns sound on.
- It plays only while it is on screen. If the user pauses it, it stays paused.
- With reduced motion on, it holds still on the poster until the user presses Play or taps it.
- It has feed index -1, and a dish's viewing time starts when the user reaches that dish. Watching the video never changes the taste profile, and does not hide a quick skip of the first dish.
- The app uses a 720x1280 file, `public/reel/anong-ulam.mp4`, kept under 5 MB for mobile data. It is cut by `scripts/render-dishes/edit.py`.

## Consequences

- The feed is rebuilt when the user returns to its tab, so the video is the first thing they see again each time.
- Windows turns reduced motion on when "Animation effects" is off, so the video will look like a still picture on such a PC.
