"""Real food for the scenes: loads the pieces harvest.py cut out of 3D scans and gives their photos a surface."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
LIB = os.environ.get("ULAM_LIB", os.path.join(os.path.dirname(ASSETS), "lib"))
_seen = {}


def surface(m, gloss=0.35, tint=(1, 1, 1), sat=1.0, gain=1.0, gamma=1.0, plain=None, depth=0.006, soft=0.0, wet=None, wet_to=None, blister=0.0, hue=0.5, unred=None):
    """The photo already holds the food's colour and its small highlights, so the surface stays quiet: a broken, soft
    shine, relief taken from the photo, and a little light passing through.
    plain: colour that replaces green flecks (chopped herbs). wet, wet_to: sauce colour below a height."""
    K = Mat.__new__(Mat); K.m, K.t = m, m.node_tree; ph = K.t.nodes["photo"]; m["weathered"] = 1
    col = ph.outputs["Color"]; sep = K.n("SeparateColor", {0: col}); r, g, b = sep.outputs[0], sep.outputs[1], sep.outputs[2]
    if plain:
        green = K.n("MapRange", {"Value": K.math("SUBTRACT", g, K.math("MULTIPLY", r, 0.96)), "From Min": 0.0, "From Max": 0.035}).outputs[0]
        col = K.mix(green, col, plain)
    if unred: col = K.mix(K.n("MapRange", {"Value": K.math("SUBTRACT", K.math("MULTIPLY", r, 0.115), g), "From Min": 0.0, "From Max": 0.02}).outputs[0], col, unred)  # pickled ginger, which no pancit has
    lum = K.n("RGBToBW", {0: col}).outputs[0]
    col = K.n("HueSaturation", {"Color": col, "Hue": hue, "Saturation": sat, "Value": gain}).outputs[0]
    if gamma != 1: col = K.n("Gamma", {"Color": col, "Gamma": gamma}).outputs[0]
    if tint != (1, 1, 1): col = K.mix(1.0, col, tint, "MULTIPLY")
    o = K.obj(); patch = K.ramp(K.noise(o, 4.5, 5, 0.6, 0.6), [(0.42, 0.0), (0.62, 1.0)]); fine = K.noise(o, 38, 6, 0.65, 0.2)
    rough = K.math("ADD", 0.62 - 0.30 * gloss, K.math("MULTIPLY", K.math("SUBTRACT", fine, 0.5), 0.30), True)
    if wet:
        z = K.n("SeparateXYZ", {0: K.pos()}).outputs[2]; w = K.n("MapRange", {"Value": K.math("ADD", z, K.math("MULTIPLY", K.math("SUBTRACT", patch, 0.5), 0.05)), "From Min": wet_to, "From Max": wet_to + 0.09, "To Min": 0.85, "To Max": 0.0}).outputs[0]
        col = K.mix(w, col, wet); rough = K.math("SUBTRACT", rough, K.math("MULTIPLY", w, 0.25), True)
    nor = K.bump(K.math("ADD", K.math("MULTIPLY", lum, 1.0), K.math("MULTIPLY", fine, 0.12)), depth, 0.8)
    if blister:  # crackling: bubbles of two sizes, brightest where they rose
        v1, v2 = K.voronoi(o, 13), K.voronoi(o, 31); up = K.math("ADD", K.math("MULTIPLY", K.ramp(v1, [(0.0, 1.0), (0.55, 0.0)]), K.ramp(K.noise(o, 3.5, 4), [(0.42, 0.0), (0.6, 1.0)])), K.math("MULTIPLY", K.ramp(v2, [(0.0, 1.0), (0.5, 0.0)]), 0.35)); nor = K.bump(up, blister, 0.9, nor)
    K.out(K.principled(base=col, rough=rough, normal=nor, coat=K.math("MULTIPLY", patch, 0.55 * gloss), coat_rough=0.20, sss=soft, sss_r=(1.0, 0.45, 0.22), sss_s=0.02))
    b = next(n for n in K.t.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Specular IOR Level"].default_value = 0.42
    return m


def scan(name, size=1.0, flip=False, side=None, **look):
    """One piece from the library. Copies share their shape and photo; each look gets its own material."""
    key = (name, tuple(sorted((k, str(v)) for k, v in look.items())))
    if key not in _seen or _seen[key].name not in bpy.data.objects:
        with bpy.data.libraries.load(os.path.join(LIB, name + ".blend"), link=False) as (src, dst): dst.objects = [n for n in src.objects if n == name or n.startswith(name)][:1]
        ob = dst.objects[0]
        for m in ob.data.materials:
            if m and "photo" in m.node_tree.nodes: surface(m, **look)
        _seen[key] = ob; ob.use_fake_user = True; print("USED", name, flush=True)
    c = _seen[key].copy(); c.data = _seen[key].data.copy(); c.use_fake_user = False; c.name = name
    c.data.transform(Matrix.Diagonal((-size if flip else size, size, size, 1)))
    if flip: c.data.flip_normals()
    if side:
        for i, m in enumerate(c.data.materials):
            if m and m.name.startswith("cut_side"): c.data.materials[i] = side
    c.location = (0, 0, 0); c.rotation_euler = (0, 0, 0); return link(c)
