"""Render frames of a saved shot. args: device pass(beauty|steam) outdir samples pct first last step
Several processes can share a folder: each frame is claimed with a placeholder file."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
a = sys.argv[sys.argv.index("--") + 1:]
dev, pas, out, spp, pct, f0, f1, step = a[0], a[1], a[2], int(a[3]), int(a[4]), *map(int, a[5:8])
s = bpy.context.scene; use_device(dev); quality(spp, (1080, 1920), pct, 7, 0.04)
if dev == "CPU": s.render.threads_mode = "FIXED"; s.render.threads = 6
for o in list(bpy.data.objects):
    if o.type == "VOLUME": o.hide_render = pas == "beauty"
    elif pas == "steam" and o.type in ("MESH",): o.is_holdout = True
if pas == "steam":
    s.render.film_transparent = True; s.render.use_motion_blur = False; s.cycles.max_bounces = 2; s.cycles.adaptive_threshold = 0.08
s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA" if pas == "steam" else "RGB"; s.render.image_settings.compression = 15
os.makedirs(out, exist_ok=True)
for f in range(f0, f1 + 1, step):
    p = os.path.join(out, f"{f:04d}.png")
    try: os.close(os.open(p, os.O_CREAT | os.O_EXCL))
    except FileExistsError: continue
    s.frame_set(f); s.render.filepath = p
    bpy.ops.render.render(write_still=True); stage(f"{dev} {pas} {f}")
