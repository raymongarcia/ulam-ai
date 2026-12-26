"""Sinigang na Baboy: pork, kangkong, sitaw, eggplant and tomato settled in a clay bowl of cloudy tamarind broth."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

Z = 0.62


def terracotta():
    M = Mat("terracotta"); o = M.obj()
    n = M.noise(o, 3, 7, 0.65, 0.4)
    col = M.ramp(n, [(0.3, (0.17, 0.055, 0.022)), (0.55, (0.34, 0.120, 0.050)), (0.8, (0.46, 0.20, 0.095))])
    h = M.n("SeparateXYZ", {0: o}).outputs[2]
    soot = M.n("MapRange", {"Value": M.math("ADD", h, M.math("MULTIPLY", n, 0.25)), "From Min": 0.55, "From Max": 0.12})
    col = M.mix(M.math("MULTIPLY", soot, 0.75), col, (0.020, 0.012, 0.009))
    rings = M.n("TexWave", {"Vector": o, "Scale": 9, "Distortion": 1.2, "Detail": 2}, bands_direction="Z")
    b = M.bump(rings, 0.010, 0.5); b = M.bump(M.noise(o, 30, 5), 0.010, 0.5, b)
    return M.out(M.principled(base=col, rough=0.55, normal=b, coat=0.18, coat_rough=0.25))


def pork_mat():
    M = Mat("pork"); o = M.obj()
    z = M.n("SeparateXYZ", {0: o}).outputs[2]
    zz = M.math("ADD", z, M.math("MULTIPLY", M.math("SUBTRACT", M.noise(o, 3.5, 4), 0.5), 0.17))
    fib = M.noise(M.scaled(o, (1.0, 7, 7)), 5, 5, 0.65, 0.6)
    meat = M.ramp(fib, [(0.30, (0.20, 0.085, 0.045)), (0.52, (0.36, 0.180, 0.105)), (0.75, (0.52, 0.30, 0.19))])
    fat = M.mix(M.noise(o, 8, 4), (0.74, 0.58, 0.40), (0.86, 0.76, 0.60))
    band = M.ramp(M.n("MapRange", {"Value": zz, "From Min": -0.24, "From Max": 0.24}),
                  [(0.0, 0.0), (0.33, 0.0), (0.37, 1.0), (0.46, 1.0), (0.50, 0.0), (0.66, 0.0), (0.70, 1.0), (0.93, 1.0)])
    col = M.mix(band, meat, fat)
    skin = M.ramp(M.n("MapRange", {"Value": zz, "From Min": 0.19, "From Max": 0.22}), [(0, 0.0), (1, 1.0)])
    col = M.mix(skin, col, (0.40, 0.185, 0.070))
    b = M.bump(fib, 0.030, 0.8); b = M.bump(M.noise(o, 20, 4), 0.006, 0.5, b)
    return M.out(M.principled(base=col, rough=0.34, normal=b, sss=0.25, sss_r=(1, 0.5, 0.3), sss_s=0.05, coat=0.5, coat_rough=0.09))


def pork(mat, seed):
    r = random.Random(seed)
    ob = block("pork", r.uniform(0.27, 0.34), r.uniform(0.20, 0.25), r.uniform(0.21, 0.24), mat, 9)
    return lump(ob, [(0.050, 2.2), (0.030, 5.0, (0.5, 2.0, 2.0)), (0.017, 10, (0.35, 2.6, 2.6)), (0.006, 24)], seed)


def eggplant_mats():
    skin = glossy_veg("egg_skin", (0.045, 0.006, 0.040), (0.13, 0.022, 0.085), 0.2, 0.004, 0.05)
    M = Mat("egg_flesh"); o = M.obj(); s = M.n("SeparateXYZ", {0: o})
    r = M.math("SQRT", M.math("ADD", M.math("POWER", s.outputs[0], 2.0), M.math("POWER", s.outputs[1], 2.0)))
    seeds = M.math("MULTIPLY", M.ramp(M.voronoi(o, 20), [(0.10, 1.0), (0.22, 0.0)]), M.ramp(r, [(0.05, 0.0), (0.08, 1.0), (0.14, 1.0), (0.17, 0.0)]))
    col = M.mix(M.noise(o, 5, 5), (0.44, 0.37, 0.16), (0.66, 0.58, 0.32))
    col = M.mix(M.math("MULTIPLY", seeds, 0.75), col, (0.22, 0.12, 0.035))
    flesh = M.out(M.principled(base=col, rough=0.3, normal=M.bump(M.noise(o, 16, 5), 0.02, 0.7), sss=0.4, sss_r=(1, 0.9, 0.4), sss_s=0.06, coat=0.6, coat_rough=0.08))
    return skin, flesh


def eggplant(skin, flesh, seed, R=0.19, t=0.13):
    side = [(R - 0.012, 0), (R, 0.012), (R + 0.004, t / 2), (R, t - 0.012), (R - 0.012, t)]
    a = lathe("egg", [(r, z - t / 2) for r, z in smooth_profile(side, 5)], skin, 48)
    b = lathe("top", [((R - 0.012) * f, t / 2 + 0.010 * (1 - f * f)) for f in np.linspace(1, 0, 14)], flesh, 48)
    c = lathe("bot", [((R - 0.012) * f, -t / 2 - 0.010 * (1 - f * f)) for f in np.linspace(0, 1, 14)], flesh, 48)
    ob = join([a, b, c]); ob.scale = (1.25, 1, 1)
    bpy.context.view_layer.update(); ob.data.transform(ob.matrix_world); ob.matrix_world = Matrix()
    return lump(ob, [(0.03, 3)], seed)


def tomato_mats():
    skin = glossy_veg("tom_skin", (0.50, 0.020, 0.006), (0.66, 0.060, 0.010), 0.14, 0.004, 0.2)
    M = Mat("tom_flesh"); o = M.obj()
    n = M.noise(o, 6, 5, 0.6, 0.8)
    col = M.ramp(n, [(0.3, (0.48, 0.030, 0.008)), (0.55, (0.68, 0.10, 0.018)), (0.75, (0.80, 0.30, 0.06))])
    return skin, M.out(M.principled(base=col, rough=0.18, normal=M.bump(n, 0.03, 0.8), sss=0.4, sss_r=(1, 0.3, 0.1), sss_s=0.08, coat=0.8, coat_rough=0.05))


def tomato(skin, flesh, seed, R=0.27, ang=math.pi / 2.4):
    n, m = 26, 22
    V, F = [], []
    for i in range(n):
        a = ang * (i / (n - 1) - 0.5)
        for j in range(m):
            t = math.pi * j / (m - 1); V.append((R * math.sin(t) * math.cos(a), R * math.sin(t) * math.sin(a), R * 0.86 * math.cos(t)))
    for i in range(n - 1):
        for j in range(m - 1):
            a = i * m + j; F.append((a, a + 1, a + m + 1, a + m))
    sk = mesh_obj("tomato", V, F, skin)
    parts = [sk]
    for sgn in (-1, 1):
        a = ang / 2 * sgn; V, F, K = [], [], 12
        for q in range(K):
            f = q / (K - 1)
            for j in range(m):
                t = math.pi * j / (m - 1); r = R * math.sin(t) * f
                dent = -0.035 * math.sin(math.pi * f) * math.sin(t) * sgn
                V.append((r * math.cos(a) + dent * math.sin(a) * -1 * sgn * sgn, r * math.sin(a) + dent * math.cos(a), R * 0.86 * math.cos(t) * (0.35 + 0.65 * f) if f > 0 else R * 0.3 * math.cos(t)))
        for q in range(K - 1):
            for j in range(m - 1):
                b = q * m + j; F.append((b, b + 1, b + m + 1, b + m) if sgn < 0 else (b, b + m, b + m + 1, b + 1))
        parts.append(mesh_obj("cutface", V, F, flesh))
    ob = join(parts); ob.data.transform(Matrix.Translation((-R * 0.6, 0, 0)))
    return lump(ob, [(0.03, 3.5)], seed)


def sitaw(mat, seed, L=0.62, R=0.034):
    r = random.Random(seed); b = r.uniform(-0.10, 0.10)
    P = bez((-L / 2, 0, 0), (-L * 0.2, b, 0.01), (L * 0.2, b, -0.01), (L / 2, 0, 0), 40)
    return tube("sitaw", P, [R * (1 + 0.09 * math.sin(i * 0.95 + seed)) * (0.88 if i in (0, 39) else 1) for i in range(40)], mat, 18)


def build():
    prof = smooth_profile([(0, 0.10), (0.55, 0.11), (1.0, 0.26), (1.30, 0.58), (1.36, 0.80), (1.33, 0.93), (1.40, 1.00), (1.47, 0.985), (1.44, 0.92),
                           (1.47, 0.78), (1.40, 0.50), (1.08, 0.16), (0.62, 0.02), (0.5, 0.0), (0, 0.0)], 8)
    pot = lathe("palayok", prof, terracotta(), 160)
    # an unseen shelf keeps the food riding at the surface, the way it piles in a full bowl
    shelf = lathe("shelf", [(0, Z - 0.24), (0.6, Z - 0.23), (1.0, Z - 0.14), (1.24, Z + 0.05), (1.30, Z + 0.6), (1.30, Z + 2.5)], None, 40); shelf.hide_render = True
    body(shelf, "PASSIVE", "MESH", friction=0.8)
    pm = pork_mat(); es, ef = eggplant_mats(); ts, tf = tomato_mats()
    gm = glossy_veg("sitaw", (0.060, 0.165, 0.016), (0.12, 0.26, 0.030), 0.22, 0.006, 0.15)
    rng = random.Random(8); items = []
    def put(o, x, y, z, rot=None):
        o.location = (x, y, z); o.rotation_euler = rot or [rng.random() * 6.28 for _ in range(3)]; items.append(o); return o
    for i, (x, y) in enumerate([(-0.45, -0.25), (0.35, -0.40), (0.05, 0.35), (-0.60, 0.45), (0.65, 0.25)]):
        put(pork(pm, i), x, y, Z + 0.25 + 0.06 * i, (rng.uniform(-.5, .5), rng.uniform(-.5, .5), rng.random() * 6.28))
    for i, (x, y) in enumerate([(0.85, -0.30), (-0.88, -0.10), (0.42, 0.78), (0.05, -0.80)]): put(eggplant(es, ef, i), x, y, Z + 0.75 + 0.1 * i, (0.5, 0.2 * i, i * 2.0))
    for i, (x, y) in enumerate([(-0.45, -0.75), (-0.38, 0.86), (0.95, 0.20)]): put(tomato(ts, tf, i), x, y, Z + 0.80 + 0.1 * i, (0.4, -1.2, 0.8 + i * 1.7))
    stage("ingredients")
    drop(items, 60, "sinigang", 110, mass=0.03, friction=0.7, margin=0.0, damp=(0.6, 0.7))
    stage("settled")
    bm = broth_mat("broth", (0.56, 0.36, 0.165), (0.96, 0.86, 0.66), 0.17)
    R = bvh([pot]).ray_cast(Vector((0, 0, Z)), Vector((1, 0, 0)))[0].x
    pool = sauce_pool("broth", bm, R + 0.002, Z, items, 130, 0.022, 0.025, 0.004)
    add_depth(pool, items + [pot])
    # wilted kangkong laid over the top
    km = leaf_mat("kangkong", (0.016, 0.062, 0.008), (0.062, 0.150, 0.020), 0.42, (0.12, 0.22, 0.04), 13, 0.22, sheen=0.25)
    sm = glossy_veg("kstem", (0.10, 0.24, 0.03), (0.20, 0.36, 0.06), 0.2, 0.004, 0.25)
    leaves = []
    for i in range(8):
        l = leaf("kang", km, rng.uniform(0.62, 0.92), rng.uniform(0.26, 0.36), 0.10, 0.038, i, thick=0.005); apply_mods(l)
        a = i * 2.4; rr = 0.30 + 0.085 * i
        l.location = (rr * math.cos(a), rr * math.sin(a), Z + 0.75 + 0.08 * i); l.rotation_euler = (rng.uniform(-.3, .3), rng.uniform(-.3, .3), rng.random() * 6.28)
        leaves.append(l)
    for i in range(4):
        o = tube("kstem", bez((-0.4, 0, 0), (-0.1, 0.12, 0.02), (0.15, -0.1, 0), (0.42, 0.05, 0.02), 26), [0.032] * 26, sm, 16)
        a = i * 1.7 + 0.5; o.location = (0.5 * math.cos(a), 0.5 * math.sin(a), Z + 0.55 + 0.07 * i); o.rotation_euler = (0, 0, a + 1); leaves.append(o)
    for i in range(10):
        o = sitaw(gm, i, rng.uniform(0.46, 0.66)); a = i * 2.1 + 0.8; rr = rng.uniform(0.25, 0.95)
        o.location = (rr * math.cos(a), rr * math.sin(a), Z + 0.30 + 0.05 * i); o.rotation_euler = (0, rng.uniform(-.2, .2), rng.random() * 6.28); leaves.append(o)
    solids = [proxy(o, 300) for o in items] + [proxy(pool, 700)]
    body(shelf, "PASSIVE", "MESH", friction=0.8)
    for s in solids: body(s, "PASSIVE", "MESH", friction=0.9)
    drop(leaves, 50, "kangkong", 48, mass=0.004, friction=0.9, margin=0.002, damp=(0.7, 0.8))
    for s in solids + [shelf]: bpy.data.objects.remove(s)
    stage("greens")
    oil_drops(R - 0.03, Z + 0.004, items + leaves, oil_mat((0.95, 0.72, 0.30)), 150, 0.010, 0.050)
    return items, leaves, pool


def setting():
    table("dark_wooden_planks", 0.10, 0.25, bright=0.95, coat=0.08)
    banana_leaf(4.6, 3.4, 7).rotation_euler = (0, 0, -0.5)
    enamel_plate(1.3, (1.9, 2.55, 0)); rice_mound((1.9, 2.55, 0.05), 0.84, 0.58)
    ts, tf = tomato_mats()
    for i, (x, y) in enumerate([(-2.0, 0.75), (-1.75, 1.30)]):
        t = lathe("tom", [(0.0, -0.20)] + [(0.27 * math.sin(a) * (1 + 0.02 * math.sin(3 * a)), -0.225 * math.cos(a)) for a in np.linspace(0.15, 2.85, 40)] + [(0, 0.185)], ts, 64)
        lump(t, [(0.03, 2.2)], i); t.location = (x, y, 0.23)


def light():
    mesh_obj("backdrop", [(-40, 26, -5), (40, 26, -5), (40, 26, 30), (-40, 26, 30)], [(0, 1, 2, 3)], None, False).hide_render = True
    world("warm_restaurant", 0.45, 2.2)
    area((-3.6, 4.4, 4.4), (0, 0, 0.6), 1500, 2.4, (1.0, 0.88, 0.72))
    area((4.5, -1.5, 3.5), (0, 0, 0.6), 420, 4.0, (1.0, 0.93, 0.84))


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    reset(3); build(); setting(); light(); stage("setting")
    camera((-0.3, -4.6, 4.5), (0.0, 0.18, 0.60), 64, 7.0, (0, -0.35, 0.72))
    weather()
    use_device(a[1]); quality(int(a[2]), (int(a[3]), int(a[3])))
    if "steam" in a: steam_volume(os.path.join(os.path.dirname(ASSETS), "work", "steam"), 64, (0.1, 0.45, 0.60), 1.05, 2.0, 0.6)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.splitext(a[0])[0] + ".blend", compress=False)
    render(a[0]); stage("rendered")
