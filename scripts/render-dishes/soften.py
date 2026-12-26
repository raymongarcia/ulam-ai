"""Smooth the steam layers: the denoiser leaves grain in alpha, and steam has no fine detail to lose. args: in_dir out_dir [sigma]"""
import os, sys
import bpy, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; src, dst = a[:2]; sig = float(a[2]) if len(a) > 2 else 4.0
os.makedirs(dst, exist_ok=True)
r = int(sig * 3); k = np.exp(-0.5 * (np.arange(-r, r + 1) / sig) ** 2); k /= k.sum()


def blur(x):
    for ax in (0, 1):
        p = np.pad(x, [(r, r) if i == ax else (0, 0) for i in range(3)], mode="edge")
        x = sum(w * np.take(p, np.arange(i, i + x.shape[ax]), axis=ax) for i, w in enumerate(k))
    return x


grain = []
for f in sorted(os.listdir(src)):
    im = bpy.data.images.load(os.path.join(src, f)); w, h = im.size
    px = np.empty(w * h * 4, "f"); im.pixels.foreach_get(px); px = px.reshape(h, w, 4)
    pre = np.concatenate([px[..., :3] * px[..., 3:], px[..., 3:]], 2); q = blur(pre)
    out = np.concatenate([np.clip(q[..., :3] / np.maximum(q[..., 3:], 1e-4), 0, 1), q[..., 3:]], 2).astype("f")
    grain.append((np.abs(np.diff(px[..., 3], axis=1)).mean(), np.abs(np.diff(out[..., 3], axis=1)).mean()))
    o = bpy.data.images.new("o", w, h, alpha=True); o.pixels.foreach_set(out.ravel()); o.filepath_raw = os.path.join(dst, f); o.file_format = "PNG"; o.save()
    bpy.data.images.remove(im); bpy.data.images.remove(o)
g = np.array(grain).mean(0); print(f"SOFTENED {len(grain)} frames, alpha grain {g[0]:.4f} -> {g[1]:.4f}", flush=True)
