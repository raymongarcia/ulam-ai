"""Build one reel shot and save it. args: shot out.blend     shots: bbq lumpia adobo sinigang (60 frames each, 9:16)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
N = 60
WORK = os.path.join(os.path.dirname(ASSETS), "work")
a = sys.argv[sys.argv.index("--") + 1:]; shot = a[0]


def cam_move(p0, p1, t0, t1, lens, fstop, f0, f1):
    ob, t, f = camera(p0, t0, lens, fstop, f0)
    glide(ob, p0, p1, N); glide(t, t0, t1, N); glide(f, f0, f1, N)
    return ob


def smoke(loc, scale, density, first, rot=0.0, color=(1, 1, 1)):
    o = steam_volume(os.path.join(WORK, "steam"), first, loc, scale, density, rot, color, sequence=(1, first, N)); o.name = "STEAM"
    return o


def sparks(n=70):
    """Embers carried by hot air: buoyancy, drag and swirling turbulence, integrated at 5 sub-steps a frame."""
    rng = random.Random(5); dt = 1 / 24 / 5
    M = Mat("spark"); m = M.out(M.n("Emission", {"Color": (1.0, 0.36, 0.06), "Strength": 45.0}))
    for i in range(n):
        o = pebble("spark", m, rng.uniform(0.0025, 0.0065), 0.3, i, 1)
        p = Vector((rng.uniform(-2.2, 2.2), rng.uniform(-1.4, 2.4), 0.5)); v = Vector((0, 0, rng.uniform(2.0, 6.0)))
        life = rng.uniform(0.5, 1.5); age = -rng.uniform(-1.2, 2.4); s0 = 1.0
        for f in range(1, N + 1):
            for _ in range(5):
                age += dt
                if age < 0 or age > life: continue
                q = p * 0.8 + Vector((0, 0, age * 2 + i))
                wind = Vector((2.4 * noise.noise(q), 2.4 * noise.noise(q + Vector((9, 3, 1))), 5.0 + 2.5 * noise.noise(q + Vector((2, 8, 5)))))
                v += (wind - v) * 3.0 * dt; p = p + v * dt
            o.location = p; k = max(0.0, 1 - age / life) ** 0.5 if 0 <= age <= life else 0.0; o.scale = (k,) * 3
            o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)


s = reset({"bbq": 4, "lumpia": 2, "adobo": 1, "sinigang": 3}[shot])
if shot == "bbq":
    import bbq
    sk, cm = bbq.build(); bbq.light()
    w = cm.node_tree.nodes["breath"].inputs["W"]
    for f, v in ((1, 0.0), (N, 0.9)): w.default_value = v; w.keyframe_insert("default_value", frame=f)
    sparks(); smoke((0.4, 0.5, 0.9), 1.25, 0.9, 28, 0.0, (0.80, 0.84, 0.92))
    cam_move((2.5, -5.3, 2.75), (1.35, -4.9, 2.35), (0.02, 0.0, 1.16), (0.02, 0.05, 1.18), 54, 4.5, (0.4, -0.75, 1.24), (0.3, -0.35, 1.24))
elif shot == "lumpia":
    import lumpia as L
    L.build("reel_rest"); L.setting(); L.light()
    rolls = [o for o in bpy.data.objects if o.name.startswith("lumpia")]
    leaf_ob = bpy.data.objects["banana_leaf"]; rng = random.Random(21)
    order = sorted(rolls, key=lambda o: o.location.z)
    for i, o in enumerate(order):
        # each roll starts above the place it came to rest in the settled pile, so the pile rebuilds itself
        m = o.matrix_world.copy(); loc = m.to_translation()
        lift = 0.9 + 0.55 * i
        rot = m.to_quaternion() @ Euler((rng.uniform(-1.2, 1.2), rng.uniform(-0.5, 0.5), rng.uniform(-0.35, 0.35))).to_quaternion()
        o.matrix_world = Matrix.LocRotScale(loc + Vector((rng.uniform(-.05, .05), rng.uniform(-.05, .05), lift)), rot, None)
    crumbs = []; wm = bpy.data.materials["wrapper"]
    for i in range(46):
        c = pebble("crumb", wm, rng.uniform(0.012, 0.030), 0.5, i, 2, (1.3, 1.0, 0.35)); h = order[i % len(order)].matrix_world.to_translation()
        c.location = h + Vector((rng.uniform(-.4, .4), rng.uniform(-.4, .4), rng.uniform(0.15, 0.5))); c.rotation_euler = [rng.random() * 6 for _ in range(3)]
        c["rb"] = {"mass": 0.0008, "friction": 0.8, "bounce": 0.35, "damp": (0.25, 0.3)}; crumbs.append(c)
    bpy.context.view_layer.update()
    fl = proxy(leaf_ob, 900); body(fl, "PASSIVE", "MESH", friction=0.75, bounce=0.25)
    pl = proxy(bpy.data.objects["plate"], 1500); body(pl, "PASSIVE", "MESH", friction=0.4, bounce=0.2)
    dp = proxy(bpy.data.objects["dip"], 400); body(dp, "PASSIVE", "MESH", friction=0.4, bounce=0.2)
    tr = record(rolls + crumbs, N, 90, 0.40, "reel_lumpia", mass=0.03, friction=0.62, margin=0.0, bounce=0.28, damp=(0.1, 0.25))
    for o in (fl, pl, dp): bpy.data.objects.remove(o)
    # impact times drive the sound
    hits = []
    for t in tr[:len(rolls)]:
        z = [m[2][3] for m in t]; vz = [b - c for b, c in zip(z[1:], z)]
        for f in range(1, len(vz)):
            if vz[f - 1] < -0.05 and vz[f] > vz[f - 1] * 0.45: hits.append((f + 1, round(-vz[f - 1], 3))); break
    json.dump(sorted(hits), open(os.path.join(WORK, "lumpia_hits.json"), "w")); print("HITS", sorted(hits), flush=True)
    cam_move((-0.75, -5.8, 2.85), (-0.15, -5.1, 2.65), (0.02, 0.0, 0.62), (0.02, 0.0, 0.40), 47, 6.3, (0, -0.45, 0.45), (0, -0.45, 0.42))
elif shot == "adobo":
    import adobo as A
    pieces, extras, bowl, pool = A.build(); A.dress(); A.setting(); A.light()
    with bpy.data.libraries.load(os.path.join(WORK, "pour2.blend")) as (src, dst): dst.objects = ["domain"]
    d = link(dst.objects[0]); d.data.materials.clear()
    m = sauce_mat("pour_sauce", (0.050, 0.0135, 0.0036), (0.20, 0.058, 0.010), 0.04); d.data.materials.append(m); m["weathered"] = 1
    # a little liquid tunnels through the bowl in the solver; hide whatever lies outside the bowl's inner wall
    nt = m.node_tree; K = Mat.__new__(Mat); K.m, K.t = m, nt
    xyz = K.n("SeparateXYZ", {0: K.pos()}); z = xyz.outputs[2]
    r = K.math("SQRT", K.math("ADD", K.math("POWER", xyz.outputs[0], 2.0), K.math("POWER", xyz.outputs[1], 2.0)))
    wall = K.math("ADD", K.math("MULTIPLY", K.math("SUBTRACT", z, 0.36), 0.485), 1.185)
    esc = K.math("MAXIMUM", K.math("LESS_THAN", z, 0.355), K.math("MULTIPLY", K.math("GREATER_THAN", r, wall), K.math("LESS_THAN", z, 0.71)))
    end = next(q for q in nt.nodes if q.type == "OUTPUT_MATERIAL"); shaded = end.inputs["Surface"].links[0].from_node
    nt.links.new(K.n("MixShader", {0: esc, 1: shaded, 2: K.n("BsdfTransparent")}).outputs[0], end.inputs["Surface"])
    d.modifiers[0].domain_settings.cache_directory = os.path.join(WORK, "pour2"); d.hide_render = False; d.name = "POUR"
    d.data.shade_smooth()
    smoke((0, 0.25, 0.42), 1.0, 1.2, 30, 0.6)
    cam_move((-1.15, -4.35, 2.75), (-0.40, -4.05, 2.55), (0.05, 0.05, 0.78), (0.05, 0.02, 0.70), 58, 5.6, (0.05, -0.35, 0.85), (0.05, -0.35, 0.80))
elif shot == "sinigang":
    import sinigang as G
    G.build(); G.setting(); G.light()
    smoke((0.1, 0.45, 0.60), 1.05, 1.9, 30, 0.6)
    cam_move((1.2, -5.2, 4.3), (0.25, -4.1, 3.5), (0.05, 0.12, 0.72), (0.0, 0.04, 0.68), 48, 6.3, (0, -0.35, 0.75), (0, -0.40, 0.75))
weather()
# These cameras look low across the food, into the key light: soften it, and let wet skin shine as one film, not as powder.
for o in bpy.data.objects:
    if o.type == "LIGHT" and o.data.energy > 500 and shot in ("adobo", "bbq"): o.data.energy *= 0.55; o.data.size *= 1.5
for m in bpy.data.materials:
    if m.name.startswith(("adobo_skin", "bbq")):
        for b in (n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"):
            for l in b.inputs["Coat Normal"].links: l.from_node.inputs["Strength"].default_value = 0.22
            b.inputs["Coat Roughness"].default_value = 0.16; b.inputs["Specular IOR Level"].default_value = 0.30
s.frame_start, s.frame_end = 1, N
if shot == "adobo":
    for f in (20, 40, 60):
        s.frame_set(f); ev = d.evaluated_get(bpy.context.evaluated_depsgraph_get()); W = [ev.matrix_world @ v.co for v in ev.data.vertices]
        hid = [w for w in W if w.z < 0.355 or (w.z < 0.71 and math.hypot(w.x, w.y) > 1.185 + (w.z - 0.36) * 0.485)]
        print("CLIP", f, "vertices", len(W), "hidden below/outside bowl", len(hid), "still showing outside", sum(1 for w in W if w not in hid and w.z < 0.68 and math.hypot(w.x, w.y) > 1.36), flush=True)
    s.frame_set(1)
s.render.use_motion_blur = shot in ("bbq", "lumpia"); s.render.motion_blur_shutter = 0.5
stage(shot + " built")
bpy.ops.wm.save_as_mainfile(filepath=a[1], compress=False)
