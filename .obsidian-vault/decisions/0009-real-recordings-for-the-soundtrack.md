---
title: The soundtrack is mixed from real recordings
date: 2026-12-27
status: accepted
---

# ADR: The soundtrack is mixed from real recordings

## Context

The reel's sound was computed: filtered noise for sizzling, sine chirps for bubbles, a string formula for the guitar. The user asked for better sound, using librosa. librosa shapes and measures sound but does not make it, so the sources had to change too.

## Decision

- `sound.py` mixes recordings: cooking from BigSoundBank, strings, cajon and shaker from the Versilian Community Sample Library. All are CC0, so commercial use is allowed and no credit is owed. `fetch_sounds.py` downloads them; they are not committed.
- librosa resamples, slows the pour, finds the crunches by their onsets, tunes the strings and checks peaks. Crunches start at the simulated landings, and the pour stops at frame 50 with the stream.
- The mix is set to -14 LUFS with peaks under -1 dB, about what TikTok, Reels and YouTube play at.
- `sound.py` runs with `uv run`, not in Blender. Its dependencies are listed at the top of the file, so the repository has no Python environment.

## Consequences

- Anyone rebuilding the reel needs `uv` and an internet connection for the first run.
- Nobody but a person can judge how it sounds: listen before publishing a change.
