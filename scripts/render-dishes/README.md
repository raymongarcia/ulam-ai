# Realistic dish renders and reel

Builds photo-style pictures of ulam, and a 10-second vertical reel, in Blender. Everything edible is modelled in code; `kit.py` holds the shared shapes, materials and physics helpers. Scenes are true to scale (1 unit = 10 cm) under real gravity.

Made with Blender 5.2.6 LTS (portable zip, no install) and rendered with Cycles.

## Setup

Pick a working folder outside the repo (about 3 GB) and call it `W`:

    python fetch_assets.py W/assets          # CC0 light and wood from Poly Haven

Copy this folder to `W/tools` and run the scripts from there: they look for `W/assets`, `W/work` and `W/fonts`. Put `Bevan-Regular.ttf` (Google Fonts, OFL) in `W/fonts` for the captions.

## Stills

    blender -b -P steam.py -- W/work/steam 80 90
    blender -b -P adobo.py -- W/out/adobo.png CUDA 160 1200 steam

`sinigang.py` takes the same arguments. `lumpia.py` and `bbq.py` ignore `steam`. Use `CPU` instead of `CUDA` without an NVIDIA card.

Those four have scenes of their own because the reel uses them. The other 42 are in `menu.py`, built from the ingredients in `parts.py`:

    blender -b -P menu.py -- W/final CUDA 60 1080                  # all of them; skips pictures already there
    blender -b -P menu.py -- W/draft CUDA 18 400 kare-kare lomi    # quick look at two

`weather()` in `kit.py` runs just before each render and gives food its real surface. Build new ingredients from `cut()`, `muscle()`, `flesh_mat()` and the other helpers rather than smooth blocks, and add a material name to `SMOOTH` only if the real thing is glossy.

Judge a new ingredient close up first: `blender -b -P closeup.py -- close.png CUDA 48`.

To add a dish, write a function in `menu.py` under `@dish("<dish id>")` using the ingredients from its recipe.

To show a still in the app, save it as `public/dish-renders/<dish id>.jpg` and add the id to `src/data/dish-renders.json` (ADR 0006).

## Reel

1. `pour.py -- W/work/pour2 96 60` bakes the sauce (about 4 minutes).
2. `reel.py -- SHOT W/work/reel_SHOT.blend` builds each shot: `bbq`, `lumpia`, `adobo`, `sinigang`.
3. `frames.py -- CUDA beauty W/frames/SHOT/beauty 32 67 1 60 1` on each `.blend`; then `CPU steam W/frames/SHOT/steam 20 30 1 60 1` for all but `lumpia`. Delete any empty PNG left by an interrupted run.
4. `soften.py -- W/frames/SHOT/steam W/frames/SHOT/steam_soft`
5. `python fetch_sounds.py W/audio` once, then `uv run sound.py W/work/sound.wav W/work/lumpia_hits.json W/audio`. This one runs outside Blender; `uv` installs librosa for it (ADR 0009). Add a folder name to save the cooking and the music separately.
6. `edit.py -- W/frames W/work/sound.wav reel.mp4` for a 1080x1920 file to post. Add `width=720 crf=MEDIUM` for the app's `public/reel/anong-ulam.mp4`, or a frame number and a PNG path to save a still such as the poster.

## What is simulated

- Resting food: rigid bodies dropped into the dish, so pieces touch and lean on each other.
- Lumpia: rigid bodies in 0.4x slow motion. The crunch sounds are placed at the simulated impacts.
- Adobo sauce: a FLIP liquid. The solver lets a little through the bowl; `reel.py` hides it.
- Steam and smoke: a buoyant gas simulation. Sparks: drag and turbulence, integrated per frame.
