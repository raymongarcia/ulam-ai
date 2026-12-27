"""Chicken Adobo: braised chicken settled in a stoneware bowl by rigid-body physics, soy-vinegar sauce, bay, peppercorn, garlic."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

SAUCE_Z = 0.40


def bowl(mat, R=1.35, H=0.72):
    prof = smooth_profile([(0, 0.075), (0.5, 0.075), (0.88, 0.14), (1.16, 0.36), (R - 0.03, H - 0.03), (R + 0.005, H), (R + 0.035, H - 0.025),
                           (1.24, 0.34), (0.98, 0.09), (0.66, 0.03), (0.62, 0.0), (0.56, 0.0), (0.54, 0.03), (0, 0.035)], 8)
    return lathe("bowl", prof, mat, 160)


def build(garnish=True):
    skin = adobo_skin()
    b = bowl(ceramic("stoneware", (0.085, 0.10, 0.12), rim=(0.20, 0.105, 0.045), z=0.72, speck=0.5))
    bp = proxy(b, 1400); body(bp, "PASSIVE", "MESH", friction=0.5)
    pieces = []
    bone = bone_mat()
    def drum(phi, r=1.22, z=0.95, pitch=0.42, roll=0.0):
        return ("d", (r * math.cos(phi), r * math.sin(phi), z), (roll, pitch, phi + math.pi))
    specs = [("t", (-0.30, 0.42, 0.62), (0.0, 0.1, 2.2)), ("t", (0.45, 0.25, 0.70), (0.1, 0.0, 0.5)),
             drum(math.radians(205), 1.20, 0.98, 0.40, 0.3), drum(math.radians(318), 1.16, 1.00, 0.42, -0.4),
             drum(math.radians(72), 1.20, 1.25, 0.40, 0.2), drum(math.radians(140), 1.12, 1.62, 0.34, 0.6),
             ("t", (0.12, -0.12, 1.45), (0.25, 0.1, 1.0))]
    for i, (k, loc, rot) in enumerate(specs):
        ob = drumstick(skin, bone, i, 1.0 + 0.05 * (i % 3)) if k == "d" else thigh(skin, i, 0.88)
        ob.location = loc; ob.rotation_euler = rot
        pieces.append(ob)
    stage("chicken modelled")
    bpy.context.view_layer.update()
    drop(pieces, 60, "adobo_chicken", mass=0.12, friction=0.75, margin=0.0, damp=(0.5, 0.7))
    stage("chicken settled")
    print("PIECES", [tuple(round(c, 2) for c in p.location) for p in pieces])
    sm = sauce_mat("adobo_sauce", (0.022, 0.0060, 0.0018), (0.17, 0.050, 0.009), fleck=(0.006, 0.004, 0.003))
    tree_obs = pieces + [b]
    wall = bvh([b])
    R = wall.ray_cast(Vector((0, 0, SAUCE_Z)), Vector((1, 0, 0)))[0].x
    pool = sauce_pool("sauce", sm, R + 0.002, SAUCE_Z, pieces)
    extras = []
    if garnish:
        stage("sauce")
        solids = [proxy(p, 700) for p in pieces] + [bp, proxy(pool, 900)]
        for s in solids: body(s, "PASSIVE", "MESH", friction=0.8)
        bay = leaf_mat("bay", (0.055, 0.060, 0.014), (0.13, 0.125, 0.030), 0.32, (0.20, 0.17, 0.06), 15, 0.12, 0.35)
        rng = random.Random(4)
        for i, (x, y, a) in enumerate([(-0.25, -0.62, 0.5), (0.55, 0.05, 2.0), (-0.55, 0.30, 3.6)]):
            l = leaf("bayleaf", bay, 0.78, 0.27, 0.10, 0.03, i, thick=0.007); apply_mods(l)
            l.location = (x, y, 1.75); l.rotation_euler = (rng.uniform(-.3, .3), rng.uniform(-.3, .3), a)
            l["rb"] = {"mass": 0.004, "damp": (0.7, 0.8)}; extras.append(l)
        pm = pepper_mat(); gm = garlic_mat()
        for i in range(34):
            a, r = rng.random() * 6.283, 1.0 * math.sqrt(rng.random())
            p = pebble("pepper", pm, rng.uniform(0.023, 0.029), 0.16, i)
            p.location = (r * math.cos(a), r * math.sin(a), 1.8 + rng.random() * 0.5)
            p["rb"] = {"shape": "SPHERE", "mass": 0.002, "damp": (0.4, 0.95)}; extras.append(p)
        for i in range(7):
            a, r = rng.random() * 6.283, 0.95 * math.sqrt(rng.random())
            c = clove(gm, i, rng.uniform(0.62, 0.8)); c.location = (r * math.cos(a), r * math.sin(a), 1.7 + rng.random() * 0.5)
            c.rotation_euler = [rng.random() * 6 for _ in range(3)]
            extras.append(c)
        drop(extras, 60, "adobo_garnish", mass=0.006, friction=0.8, damp=(0.3, 0.4))
        for s in solids:
            if s.name.endswith("_px"): bpy.data.objects.remove(s)
        stage("garnish settled")
    oil_drops(R - 0.02, SAUCE_Z + 0.004, pieces + extras, oil_mat((0.80, 0.34, 0.06)), 70)
    return pieces, extras, b, pool


def dress():
    """Garlic, pepper and oil afloat in the sauce, as in the other stews."""
    import parts
    class Bowl: pass
    p = Bowl(); p.R, p.z = 1.17, SAUCE_Z; p.solid = [o for o in bpy.data.objects if o.type == "MESH" and o.name.split(".")[0] in ("bowl", "sauce", "drum", "thigh", "bayleaf", "clove")]
    p.tree = lambda: bvh(p.solid); parts.bits(p, 46, 7, False)


def setting():
    """Table, rice, calamansi and window light."""
    table("wood_table_worn", 0.085, 0.35, bright=0.75, coat=0.12)
    enamel_plate(1.435, (1.30, 2.45, 0))
    rice_mound((1.30, 2.45, 0.05), 0.92, 0.62)
    banana_leaf(5.2, 3.0, 2).rotation_euler = (0, 0, 0.35)
    rind, face = citrus_rind(), citrus_face()
    for i, (x, y) in enumerate([(-1.72, 0.82), (-1.50, 1.20)]):
        c = calamansi(rind, None, i); c.location = (x, y, 0.19); c.rotation_euler = (0.5 * i, 0.4, i)
    h = calamansi(rind, face, 3); h.location = (-1.80, 0.36, 0.17); h.rotation_euler = (0.42, -0.25, 0.4)


def light():
    mesh_obj("backdrop", [(-40, 26, -5), (40, 26, -5), (40, 26, 30), (-40, 26, 30)], [(0, 1, 2, 3)], None, False).hide_render = True
    world("warm_restaurant", 0.45, 2.2)
    area((-3.6, 4.6, 4.6), (0, 0, 0.4), 1500, 2.4, (1.0, 0.86, 0.68))
    area((4.5, -1.5, 3.5), (0, 0, 0.4), 420, 4.0, (1.0, 0.93, 0.84))


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    out, dev, samples, res = a[0], a[1], int(a[2]), int(a[3])
    import time; t = time.time()
    reset(1); build(); setting(); stage("setting"); light()
    camera((-0.45, -4.7, 3.9), (0.02, 0.22, 0.50), 66, 7.0, (-0.1, -0.35, 0.75))
    dress()
    weather()
    use_device(dev); quality(samples, (res, res))
    print("BUILD", round(time.time() - t, 1)); t = time.time()
    if "steam" in a: steam_volume(os.path.join(os.path.dirname(ASSETS), "work", "steam"), 78, (0, 0.1, 0.42), 1.0, 2.2, 0.6)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.splitext(out)[0] + ".blend", compress=False); stage("saved")
    if samples: render(out); stage("rendered")
