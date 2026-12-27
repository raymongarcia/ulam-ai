"""Dishes built from 3D scans of real food (scans.py), in the bowls, physics and light of menu.py.
args: out_dir device samples size dish-id..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import menu, scans
from menu import *
from scans import scan


def seat(o, x, y, z, turn=0.0, sink=0.0):
    """Stand a mound with its cut edge at height z."""
    low = min(v.co.z for v in o.data.vertices); o.location = (x, y, z - low - sink); o.rotation_euler = (0, 0, turn); bpy.context.view_layer.update(); return o


def broth_mat(name, murk, tint, k=0.3, oil=(0.96, 0.66, 0.20)):
    """Clear soup: golden where it is deep, see-through over the food, with flat round eyes of oil on top."""
    M = Mat(name); m = M.m; m["weathered"] = 1; p = M.pos(); d = M.attr("depth").outputs["Fac"]; fade = M.math("SUBTRACT", 1.0, M.math("EXPONENT", M.math("DIVIDE", d, -0.62)))
    size = M.math("MULTIPLY", M.noise(p, 3.1, 3), 0.55); eye = lambda sc: M.ramp(M.math("ADD", M.voronoi(p, sc), size), [(0.36, 1.0), (0.385, 0.0)]); ring_ = lambda sc: M.ramp(M.math("ADD", M.voronoi(p, sc), size), [(0.345, 0.0), (0.37, 1.0), (0.395, 0.0)]); eyes = M.math("MAXIMUM", eye(4.6), M.math("MULTIPLY", eye(9.5), 0.8)); rim = M.math("MAXIMUM", ring_(4.6), ring_(9.5))
    deep = M.mix(M.noise(p, 2.0, 5, 0.6, 0.8), tuple(c * 0.62 for c in murk), tuple(c * 0.95 for c in murk)); deep = M.mix(M.math("MULTIPLY", eyes, 0.45), deep, tuple(c * 0.8 for c in oil)); thin = M.mix(M.math("MULTIPLY", eyes, 0.55), tint, oil); thin = M.mix(M.math("MULTIPLY", rim, 0.35), thin, (1.0, 0.92, 0.70))
    b = M.bump(M.noise(p, 4, 3), 0.010, 0.4); body_ = M.principled(base=deep, rough=0.4, spec=0.0, sss=0.35, sss_r=(1, 0.7, 0.35), sss_s=0.10); inner = M.n("MixShader", {0: M.math("MULTIPLY", fade, 0.92), 1: M.n("BsdfTransparent", {"Color": thin}), 2: body_})
    return M.out(M.n("MixShader", {0: M.n("Fresnel", {"IOR": 1.34, "Normal": b}), 1: inner, 2: M.n("BsdfGlossy", {"Color": (1, 1, 1), "Roughness": 0.05, "Normal": b})}))


def natural_leaf():
    """A cut banana leaf is never one green: older towards the edge, paler along the ribs, dull where it was wiped."""
    for m in bpy.data.materials:
        if not m.use_nodes or not m.get("leaf") or not m.name.startswith("banana"): continue
        K = Mat.__new__(Mat); K.m, K.t = m, m.node_tree; m["weathered"] = 1; b = next(n for n in K.t.nodes if n.type == "BSDF_PRINCIPLED"); i = b.inputs["Base Color"]; o = K.pos()
        big, streak = K.noise(o, 0.9, 5, 0.6, 0.8), K.noise(K.scaled(o, (0.7, 7, 1)), 1.6, 6, 0.6); src = i.links[0].from_socket if i.links else tuple(i.default_value)
        c = K.mix(1.0, src, K.ramp(big, [(0.30, (0.52, 0.62, 0.42)), (0.50, (0.86, 0.90, 0.70)), (0.72, (1.25, 1.10, 0.62))]), "MULTIPLY"); c = K.mix(1.0, c, K.ramp(streak, [(0.3, (0.82, 0.86, 0.80)), (0.7, (1.12, 1.08, 1.0))]), "MULTIPLY")
        K.put(i, K.n("HueSaturation", {"Color": c, "Saturation": 0.86, "Value": 0.82}).outputs[0]); K.put(b.inputs["Roughness"], K.n("MapRange", {"Value": K.noise(o, 2.6, 6, 0.65, 0.5), "From Min": 0.35, "From Max": 0.65, "To Min": 0.34, "To Max": 0.60}).outputs[0]); b.inputs["Coat Weight"].default_value = 0.0
        for n in K.t.nodes:
            if n.type == "BUMP": n.inputs["Strength"].default_value *= 0.35


def rice(x, y, size=1.15, turn=0.0):
    r = scan("rice_plate", size * 1.05, gloss=0.12, plain=(0.72, 0.71, 0.66), sat=0.5, gain=0.96, gamma=0.75, depth=0.010); r.data.transform(Matrix.Diagonal((1, 1, 0.80, 1))); seat(r, x, y, 0.05, turn, 0.02); grains(r, 1300, 0.72 * size, x, y); return r


def grains(o, n, R, x, y, seed=5):
    """Loose grains on top of scanned rice: up close, rice is seen grain by grain."""
    m = food("grain", [(0.74, 0.71, 0.62), (0.90, 0.88, 0.82)], 9, 0.40, sss=0.35, coat=0.15); g = tube("grain", [(0.074 * (i / 8 - 0.5), 0, 0.004 * math.sin(i * 0.8)) for i in range(9)], [0.0125 * math.sqrt(max(0.06, 1 - (i / 4 - 1) ** 2)) for i in range(9)], m, 8)
    sprinkle("rice_grain", g, n, R, bvh([o]), seed, (x, y), tilt=0.7, lift=0.002)


def setting(kind, k):
    """What stands behind the dish, out of focus."""
    if kind in ("rice", "leaf", "chili", "bagoong"):
        x = -1.7 * k if kind == "bagoong" else 1.75 * k; enamel_plate(1.35, (x, 2.62, 0)); rice(x - 0.05 * k, 2.55, 1.15, 0.8)
    if kind in ("calamansi", "rice"): calamansis([(-1.86 * k, 0.95, 0.16, False), (-1.62 * k, 1.36, 0.16, False)] + ([(-2.02 * k, 0.48, 0.17, True)] if kind == "calamansi" else []), 3)
    if kind == "bagoong": dip((1.80 * k, 1.55, 0.0), (0.16, 0.030, 0.018), (0.34, 0.085, 0.045), 0.5)
    if kind == "chili":
        for i, (x, y, a) in enumerate(((-1.95, 0.75, 0.5), (-1.80, 1.10, 0.9), (-2.05, 1.30, 0.2))): c = chilies(1, i != 1, 0.5)[0]; c.location = (x * k, y, 0.05); c.rotation_euler = (0, 0, a)


def garnish(id):
    """Pepper, garlic and herbs on the sauce. No oil beads: they catch the light like chrome."""
    p = getattr(Pot, "last", None)
    if id in OILY and p: bits(p, 60, 11, id not in ("chop-suey",))


def photograph(id, path, dev, spp, size):
    """menu.shoot with window light from one side and deeper shadows."""
    Pot.last = None; scans._seen.clear()
    if id == "pork-bbq":  # over live coals at dusk, in the barbecue scene's own light
        reset(4); barbecue(); camera((1.9, -4.6, 3.55), (0.22, -0.05, 1.08), 66, 5.6, (0.35, -0.55, 1.22)); weather(); use_device(dev); quality(spp, (size, size), threshold=0.045); render(path); return stage(id + " rendered")
    d = MENU[id]; reset(sum(map(ord, id))); d["fn"](); stage(id + " built")
    t, sc, rot, br = d["wood"]; table(t, sc, rot, bright=br, matte=0.55); k = -1 if d["flip"] else 1; setting(d["back"], k)
    if d["cam"] == "bowl" and d["back"] in ("rice", "leaf", "chili", "calamansi"): banana_leaf(5.0, 3.2, 5).rotation_euler = (0, 0, -0.45 if d["flip"] else 0.40)
    world("warm_restaurant", 0.34, 2.2 if k > 0 else 0.6); area((-3.7 * k, 3.6, 4.2), (0, 0, 0.3), 1400, 2.8, (1.0, 0.94, 0.85)); area((4.5 * k, -2.2, 3.2), (0, 0, 0.4), 150, 4.5, (1.0, 0.95, 0.90))
    c, tg, lens, f = CAMS[d["cam"]]; camera((c[0] * k, c[1], c[2]), tg, lens, 5.6, f)
    if d["steam"] and os.path.isdir(os.path.join(os.path.dirname(ASSETS), "work", "steam")): steam_volume(os.path.join(os.path.dirname(ASSETS), "work", "steam"), d["steam"], (0.1 * k, 0.5, 0.45), 1.0, 0.9, 0.6 * k)
    natural_leaf(); garnish(id); weather(); s = bpy.context.scene; s.view_settings.exposure = 0.12
    use_device(dev); quality(spp, (size, size), threshold=0.045); render(path); stage(id + " rendered")


def brighter(m, gain, sat=1.0, tint=(1, 1, 1)):
    K = Mat.__new__(Mat); K.m, K.t = m, m.node_tree
    for b in [n for n in K.t.nodes if n.type == "BSDF_PRINCIPLED"]: i = b.inputs["Base Color"]; K.put(i, K.mix(1.0, K.n("HueSaturation", {"Color": i.links[0].from_socket, "Saturation": sat, "Value": gain}).outputs[0], tint, "MULTIPLY"))
    m["weathered"] = 1; return m


ROLL = ("roll0", "roll1", "roll4")
FRIED_LOOK = dict(gloss=0.24, gain=1.0, sat=1.04, gamma=1.08, tint=(1.0, 0.96, 0.84))


@dish("lechon-kawali", cam="plate", back="none")
def _():
    p = Plate(1.62, True); bm = brighter(belly_mat(), 1.12, 1.0, (1.0, 0.95, 0.84)); it = [scan(f"chop{(0, 1, 6, 7, 0, 4, 6, 1, 9, 6, 0, 1, 7)[i]}", 0.90 + 0.03 * (i % 3), i in (4, 6, 9, 11), bm, gloss=0.28, gain=1.05, tint=(1.0, 0.96, 0.86), blister=0.006) for i in range(13)]
    spots = [(0.62 * math.cos(a), 0.54 * math.sin(a), 0.36) for a in np.linspace(0.2, 6.48, 8)[:-1]] + [(-0.05, 0.02, 0.36)] + [(0.36 * math.cos(a), 0.32 * math.sin(a), 0.80) for a in (0.9, 2.4, 3.9, 5.5)] + [(0.0, 0.04, 1.20)]
    for i, (o, (x, y, z)) in enumerate(zip(it, spots)): o.location = (x - 0.14, y - 0.12, z); o.rotation_euler = (0, 0, i * 1.1 + 0.4)
    p.fill(it, "real_kawali", placed=True, faces=60, damp=(0.7, 0.97), friction=1.0)
    dip((1.12, 1.0, 0.10), (0.15, 0.050, 0.012), (0.40, 0.17, 0.05), 0.46, (0.50, 0.02, 0.005)); sprinkle("g", garlic_bits(), 22, 1.1, bvh([p.leaf]), 3)


@dish("pinoy-fried-chicken", cam="plate", wood=RED_WOOD)
def _():
    p = Plate(1.62, True); it = [scan("fried_pair", 0.84, **FRIED_LOOK), scan("fried_pair", 0.80, True, **FRIED_LOOK), scan("fried_pair", 0.82, True, **FRIED_LOOK)]
    for o, l, a in zip(it, ((-0.56, -0.18, 0.50), (0.52, -0.40, 0.60), (0.10, 0.48, 0.80)), ((0, 0, 0.35), (0, 0, 3.9), (0, 0, 1.7))): o.location = l; o.rotation_euler = a
    p.fill(it, "real_fried", placed=True, faces=140); dip((1.14, 1.0, 0.10), (0.17, 0.062, 0.018), (0.36, 0.17, 0.06), 0.46); calamansis([(-1.10, 0.98, 0.30, True), (-0.86, 1.16, 0.32, True)])


@dish("lumpiang-shanghai", cam="plate", wood=RED_WOOD, back="none")
def _():
    p = Plate(1.62, True); it = [scan(ROLL[(0, 2, 1, 0, 2, 0, 1, 2, 0)[i]], 1.0, i % 3 == 1, gloss=0.26, gain=1.06) for i in range(9)]
    for o in it: o.data.transform(Matrix.Diagonal((1.16, 0.86, 0.90, 1)))
    for i, o in enumerate(it): r = i // 5; o.location = (-0.80 + 0.36 * (i % 5) + 0.18 * r, -0.18 + 0.07 * math.sin(i * 2.1) + 0.03 * r, 0.30 + 0.32 * r); o.rotation_euler = (0, 0, 1.30 + 0.10 * math.sin(i * 1.7))
    p.fill(it, "real_lumpia", placed=True, faces=90, damp=(0.5, 0.7)); dip((1.10, 0.98, 0.10), (0.46, 0.022, 0.006), (0.62, 0.06, 0.010), 0.46); calamansis([(-1.10, 0.92, 0.30, True), (-0.86, 1.12, 0.32, True)])


@dish("chicken-curry", wood=DARK, steam=52)
def _():
    p = Pot("ink"); sc = sauce_mat("curry_sauce", (0.46, 0.235, 0.014), (0.62, 0.37, 0.045), 0.04)
    m = seat(scan("curry", 1.12, gloss=0.50, gain=1.04, sat=1.08, gamma=1.12, hue=0.518, tint=(1.0, 1.0, 0.76), wet=(0.52, 0.285, 0.020), wet_to=p.z + 0.03), 0.0, -0.02, p.z, 0.5, 0.36); p.items.append(m); p.solid.append(m)
    for i, (nm, x, y, z, r) in enumerate((("bird0", -0.36, -0.42, 0.10, (0.25, 0.1, 0.9)), ("bird1", 0.42, 0.40, 0.13, (-0.2, 0.2, 2.4)), ("bird3", 0.62, -0.30, 0.08, (0.2, -0.2, 0.2)))):
        o = scan(nm, 0.95, gloss=0.55, gain=0.98, sat=0.95, hue=0.52, tint=(1.0, 0.96, 0.58), wet=(0.52, 0.285, 0.020), wet_to=p.z + 0.05); o.location = (x, y, p.z + z); o.rotation_euler = r; bpy.context.view_layer.update(); p.items.append(o); p.solid.append(o)
    p.pour(sc)


# ---------------------------------------------------------------- shared cuts
def some(names, n, size=1.0, seed=0, vary=0.10, **look):
    """n pieces, in turn from the named scans, no two the same size or the same way round."""
    r = random.Random(seed); look = {**dict(gloss=0.35, gamma=1.08, tint=(1.0, 0.97, 0.88)), **look}; return [scan(names[i % len(names)], size * r.uniform(1 - vary, 1 + vary), r.random() < 0.5, **look) for i in range(n)]


SLICE, CHUNK, RIB = [f"slice{i}" for i in range(5)], [f"chunk{i}" for i in (0, 1, 2, 3, 4, 5, 6, 7, 8)], [f"rib{i}" for i in range(6)]
SPUD, CAR, TOMATO, TOFU = ["spud0", "spud1", "spud2"], ["carrot0", "carrot1"], ["wedge0", "wedge1", "wedge2"], [f"tofu{i}" for i in range(4)]
BIRDS, KROP, LEAVES = ["bird0", "bird1", "bird3", "breast"], ["cabbage0", "cabbage1", "cabbage3"], ["leaf0", "leaf1", "leaf2"]


BIRD_SOUP = dict(gloss=0.45, sat=0.72, gain=1.22, gamma=0.95, hue=0.522, tint=(1.0, 0.94, 0.74))


def bay(n):
    import adobo as A
    m = leaf_mat("bay", (0.030, 0.050, 0.012), (0.085, 0.110, 0.030), 0.40, (0.14, 0.15, 0.05), 10, 0.15); return [apply_mods(leaf("bayleaf", m, 0.62, 0.21, 0.10, 0.03, i, thick=0.007)) for i in range(n)]


def beef(n, size, c, z, seed=0):
    """Braised beef: the scanned glazed top, and torn fibres down the cut sides."""
    side = brighter(muscle("beef_side", (0.10, 0.034, 0.014), (0.20, 0.076, 0.032), (0.34, 0.155, 0.075), 0.30, c, 0.35), 1.0); r = random.Random(seed)
    return [scan(RIB[i % 6], size * r.uniform(0.88, 1.1), r.random() < 0.5, side, gloss=0.40, gain=1.9, sat=1.25, gamma=1.0, tint=(1.0, 0.86, 0.72), wet=c, wet_to=z) for i in range(n)]


def stew(kind, fill, sauce, key, top=(), depth=0.20, z=None, gap=0.46, soup=False, seed=1, spread=0.8, tgap=0.5, tseed=2, flat=0.7):
    p = Pot(kind, z); items = fill(p.z) if callable(fill) else fill; p.fill(items, "r2_" + key, depth, seed=seed, spread=spread, flat=flat).pour(sauce, soup)
    if top: p.top(list(top), "r2_" + key + "_top", tgap, seed=tseed)
    return p


# ---------------------------------------------------------------- stews
@dish("pork-menudo")
def _():
    c = (0.27, 0.052, 0.008); stew("cream", lambda z: [(some(CHUNK, 13, 0.86, 1, wet=c, wet_to=z, gamma=1.2, hue=0.49) + some(SPUD, 7, 0.72, 2, wet=c, wet_to=z) + some(CAR, 7, 0.85, 3), 0.38), (hotdogs(5), 0.36)], sauce_mat("menudo_sauce", TOM, TOM2), "menudo", some(CHUNK, 7, 0.86, 7, gamma=1.2, tint=(1.0, 0.82, 0.66)) + some(SPUD, 4, 0.70, 5) + some(CAR, 3, 0.85, 6) + hotdogs(3) + peppers(4) + peppers(3, GREEN), 0.14, tgap=0.42)

@dish("beef-kaldereta", wood=DARK, steam=40)
def _():
    c = (0.24, 0.045, 0.008); p = stew("rust", lambda z: [(beef(8, 0.92, c, z, 4), 0.56), (some(SPUD, 5, 0.95, 2, wet=c, wet_to=z) + some(CAR, 6, 1.0, 3), 0.44)], sauce_mat("kald_sauce", (0.115, 0.020, 0.004), (0.30, 0.072, 0.012)), "kaldereta", peppers(5) + peppers(3, GREEN) + chilies(2)); sprinkle("ch", cheese(), 40, 0.6, p.tree(), 4)

@dish("chicken-afritada")
def _():
    c = (0.27, 0.058, 0.009); look = dict(gloss=0.5, wet=c, tint=(1.0, 0.80, 0.62), gamma=1.15); stew("white", lambda z: [(some(["leg0"], 2, 0.95, 4, wet_to=z + 0.02, **look) + some(BIRDS, 4, 0.92, 5, wet_to=z + 0.02, **look), 0.80), (some(CAR, 6, 1.0, 6) + some(SPUD, 6, 0.9, 7, wet=c, wet_to=z), 0.42)], sauce_mat("afr_sauce", (0.20, 0.034, 0.006), (0.42, 0.115, 0.020)), "afritada", peppers(5) + peppers(4, GREEN), 0.13, seed=8)

@dish("ginataang-manok", back="leaf")
def _():
    c = (0.80, 0.70, 0.48); look = {**BIRD_SOUP, "wet": c, "sat": 0.66, "gain": 1.30, "gamma": 0.88}; p = stew("sage", lambda z: [(some(["bird0", "breast", "bird1", "bird3"], 6, 0.98, 6, wet_to=z + 0.05, **look), 0.76), (sayotes(6), 0.5)], sauce_mat("gata", COCO, COCO2, 0.10), "gmanok", gingers(7), 0.12, tgap=0.4); malunggay(p, 120)

@dish("bicol-express", wood=DARK, back="chili")
def _():
    c = (0.70, 0.52, 0.28); r = glossy_veg("rr", (0.55, 0.012, 0.006), (0.72, 0.035, 0.008)); g = glossy_veg("gg", (0.10, 0.27, 0.02), (0.24, 0.42, 0.05))
    p = stew("ink", lambda z: [(some(SLICE, 12, 0.72, 1, wet=c, wet_to=z + 0.02) + some(CHUNK, 9, 0.90, 2, wet=c, wet_to=z + 0.02, sat=0.8), 0.44)], sauce_mat("bicol_sauce", (0.60, 0.40, 0.18), (0.80, 0.64, 0.40), 0.08, fleck=(0.50, 0.03, 0.006)), "bicol", some(SLICE, 9, 0.74, 11, sat=0.9) + some(CHUNK, 5, 0.90, 12, sat=0.8) + chilies(4, False, 0.62, 0.05) + chilies(3, True, 0.42, 0.036), 0.14, tgap=0.44); t = p.tree(); sprinkle("cr", ring(r, 0.036, 0.016, 0.03), 40, 1.0, t, 5); sprinkle("cg", ring(g, 0.045, 0.018, 0.03), 30, 1.0, t, 6)

@dish("kare-kare", wood=DARK, back="bagoong")
def _():
    c = (0.44, 0.185, 0.032); stew("clay", lambda z: [(beef(7, 0.98, c, z, 2), 0.60), (eggplants(5), 0.5)], sauce_mat("peanut", (0.42, 0.165, 0.024), (0.66, 0.33, 0.075), 0.12, bump=0.02), "karekare", sitaws(9) + [pechay(i, 0.95) for i in range(3)], 0.24)

@dish("pork-giniling")
def _():
    p = Pot("slate", 0.40); c = (0.26, 0.046, 0.008); core(food("gcore", [(0.12, 0.030, 0.010), (0.28, 0.085, 0.026)], 9, coat=0.3, bump=(14, 0.05)), 1.12, 0.34, 0.34, sink=0.03); p.solid.append(bpy.data.objects["core"]); p.pour(sauce_mat("gin_sauce", (0.17, 0.030, 0.006), (0.36, 0.095, 0.017)))
    mound("gr", ground(sauce=c), 1700, 1.14, 0.36, 0.38, 0.06, 2); t = p.tree(); pick_ = lambda n, k, look: some(n, 1, k, 3, vary=0, **look)[0]; w = dict(wet=c, wet_to=-1, gamma=1.15)
    for i, (n, k, m) in enumerate((("spud0", 0.40, 20), ("spud1", 0.36, 20), ("carrot0", 0.50, 22), ("carrot1", 0.56, 18))): sprinkle(f"d{i}", pick_([n], k, w), m, 1.0, t, 3 + i, tilt=0.9, lift=0.07)
    sprinkle("pe", bean([(0.05, 0.14, 0.02), (0.12, 0.26, 0.05)], 0.046, (1, 1, 1)), 30, 1.0, t, 9, lift=0.08)


@dish("ginisang-sardinas", wood=DARK)
def _():
    c = (0.24, 0.044, 0.007); flesh = food("sard_cut", [(0.20, 0.085, 0.045), (0.36, 0.19, 0.11), (0.50, 0.30, 0.19)], 11, 0.5, (22, 0.02), coat=0.2)
    f = lambda z: [scan(f"sardine{i % 3}", 0.98, i % 2 == 1, flesh, gloss=0.45, gain=1.0, sat=0.9, wet=c, wet_to=z + 0.03) for i in range(9)]
    stew("cream", lambda z: [(f(z), 0.56), (some(TOMATO, 4, 0.72, 3), 0.5)], sauce_mat("sardine_sauce", TOM, TOM2), "sardinas", onions(7) + peppers(4) + peppers(3, GREEN), 0.20, tgap=0.44)

@dish("ginataang-kalabasa", back="leaf")
def _():
    m = flesh_mat("squash", [(0.62, 0.215, 0.010), (0.80, 0.33, 0.020), (0.88, 0.45, 0.055)], ((0.014, 0.042, 0.008), (0.075, 0.125, 0.026)), 0.6, (0.80, 0.58, 0.28), 0.25)
    p = Pot("slate"); p.fill([(many(17, lambda i: cut(m, (0.25, 0.21, 0.19), 6, i, 0.52), 6), 0.48)], "kalabasa", 0.20)
    soak(p, ((-0.46, -0.44, 0.5, 0.42, 0.08, -0.08), (0.36, -0.50, 2.5, 0.46, -0.10, 0.08), (0.66, 0.24, 4.4, 0.42, 0.06, 0.10), (0.02, 0.36, 0.9, 0.44, -0.08, -0.06), (-0.66, 0.26, 3.3, 0.48, 0.06, 0.10)), 1.14)
    p.pour(sauce_mat("kal_sauce", (0.74, 0.44, 0.13), (0.86, 0.66, 0.34), 0.09)); p.top(sitaws(6), "r6_kal_sitaw", 0.5, 0.95); malunggay(p, 90)

@dish("pinakbet", wood=DARK)
def _():
    m = flesh_mat("squash", [(0.62, 0.215, 0.010), (0.80, 0.33, 0.020), (0.88, 0.45, 0.055)], ((0.014, 0.042, 0.008), (0.075, 0.125, 0.026)), 0.6, (0.15, 0.055, 0.015), 0.25); c = (0.16, 0.06, 0.016)
    stew("clay", lambda z: [(many(8, lambda i: cut(m, (0.25, 0.20, 0.18), 6, i, 0.52), 6) + some(SLICE, 7, 0.72, 2, wet=c, wet_to=z), 0.48), (eggplants(6) + some(TOMATO, 4, 0.72, 3) + many(5, ampalaya, 5), 0.52)], sauce_mat("bagoong_sauce", (0.13, 0.048, 0.014), (0.34, 0.16, 0.05)), "pinakbet", some(SLICE, 5, 0.72, 9) + sitaws(9) + some(TOMATO, 2, 0.7, 8), 0.13, z=0.52, tgap=0.44)

@dish("paksiw-na-bangus")
def _():
    p = Pot("white", 0.50); flesh = food("bangus_cut", [(0.66, 0.54, 0.40), (0.82, 0.72, 0.58)], 8, 0.35, (12, 0.01), 0.3, coat=0.4); f = [scan(f"bangus{k}", 1.02, False, flesh, gloss=0.5, gain=1.02) for k in (0, 1, 3)]
    for o, l, a in zip(f, ((-0.42, -0.34, 0.60), (0.44, -0.30, 0.61), (0.06, 0.44, 0.62)), (0.35, 0.9, -0.25)): o.location = l; o.rotation_euler = (0.10, 0, a)
    bpy.context.view_layer.update(); p.items += f; p.solid += f; p.pour(broth_mat("vinegar", (0.52, 0.40, 0.20), (0.96, 0.90, 0.72), 0.30), True); p.top(eggplants(3) + many(3, ampalaya, 3), "r2_paksiw", 0.46); p.top(gingers(10) + onions(5), "r2_paksiw_top", 0.36, seed=5)

@dish("chicken-adobo", steam=48)
def _():
    c = (0.050, 0.0135, 0.0036); look = dict(gloss=0.55, plain=(0.10, 0.035, 0.012), wet=c, gamma=1.30, sat=1.0, tint=(0.80, 0.52, 0.34)); p = Pot("ink"); it = [scan("leg0", 1.02, i == 1, wet_to=p.z + 0.02, **{**look, "gain": 0.92, "tint": (0.72, 0.42, 0.25)}) for i in range(2)] + some(["bird0", "breast", "bird2", "bird1"], 4, 0.96, 3, wet_to=p.z + 0.02, **look)
    p.fill([(it[:2], 0.85), (it[2:], 0.72)], "r2_adobo", 0.15, seed=9).pour(sauce_mat("adobo_sauce", c, (0.20, 0.058, 0.010), 0.04)); p.top(bay(4), "r2_adobo_bay", 0.6, 0.6)
    sprinkle("clove", pebble("clove", food("gclove", [(0.60, 0.38, 0.14), (0.78, 0.58, 0.28)], 6, 0.3, coat=0.4), 0.060, 0.15, 2, 3, (1.5, 1, 0.9)), 9, 0.8, p.tree(), 7, lift=0.02); bits(p, 40, 7, False)

@dish("laing", back="chili")
def _():
    p = Pot("cream", 0.42); c = (0.60, 0.52, 0.30); G = dict(gloss=0.40, gain=1.25, sat=0.95, gamma=0.92, wet=c, wet_to=p.z + 0.03)
    for x, y, a, k, fl in ((-0.28, 0.10, 0.6, 0.98, False), (0.34, 0.06, 2.5, 0.92, True), (0.02, -0.30, 4.0, 0.90, False)): m = scan("greens", k, fl, **G); m.data.transform(Matrix.Diagonal((0.92, 1.0, 1.25, 1))); seat(m, x, y, p.z, a, 0.08); p.items.append(m); p.solid.append(m)
    pass; p.pour(sauce_mat("laing_cream", (0.46, 0.40, 0.20), (0.74, 0.67, 0.44), 0.08)); p.top(some(SLICE, 5, 0.50, 2) , "r2_laing", 0.42, 0.6)
    t = p.tree(); sprinkle("cr", ring(glossy_veg("rr", (0.55, 0.012, 0.006), (0.72, 0.035, 0.008)), 0.036, 0.016, 0.03), 34, 0.9, t, 5, lift=0.02); cream = sauce_mat("cream_blob", (0.62, 0.54, 0.32), (0.82, 0.75, 0.54), 0.08); sprinkle("cb", pebble("cb", cream, 0.075, 0.35, 2, 3, (1.7, 1.0, 0.25)), 22, 0.9, t, 8, tilt=0.15, sc=(0.5, 1.2), lift=0.0)
    p.top(chilies(2, True, 0.42, 0.036), "r2_laing_chili", 0.4, 0.5, seed=4)


# ---------------------------------------------------------------- soups

@dish("tinolang-manok", wood=DARK, steam=64)
def _():
    p = stew("white", lambda z: [(some(["bird1", "bird0", "bird3", "bird1", "bird0"], 5, 1.0, 16, **BIRD_SOUP), 0.76), (sayotes(6), 0.5)], broth_mat("tinola", (0.68, 0.46, 0.18), (0.97, 0.90, 0.68), 0.30), "tinola", gingers(7), 0.13, soup=True, tgap=0.4); malunggay(p, 150)

@dish("nilagang-baka", steam=58)
def _():
    stew("white", lambda z: [(beef(5, 0.98, (0.30, 0.20, 0.10), -1, 3), 0.62), (some(SPUD, 4, 1.05, 2) + some(["corn0", "corn1"], 3, 0.95, 5, gain=1.08, hue=0.518, tint=(1.0, 1.0, 0.86)), 0.52)], broth_mat("nilaga", (0.52, 0.38, 0.17), (0.97, 0.90, 0.70), 0.30), "nilaga", some(LEAVES, 3, 0.80, 6, sat=0.62, gain=0.80, tint=(0.98, 1.0, 0.76)) + [pechay(1, 0.95)], 0.15, soup=True, tgap=0.62)

@dish("sinigang-na-baboy", wood=DARK, steam=44)
def _():
    lab = food("labanos", [(0.72, 0.66, 0.50), (0.86, 0.82, 0.70)], 3, 0.25, (9, 0.004), 0.6, (1, 0.9, 0.7), 0.08, 0.5); p = stew("clay", lambda z: [(some(SLICE, 6, 0.95, 2) + some(["chunk0", "chunk3", "chunk4"], 4, 1.1, 4, sat=0.8), 0.56), (some(TOMATO, 4, 0.80, 3) + many(4, lambda i: disc(lab, lab, 0.20, 0.055, i)), 0.5)], broth_mat("sinigang", (0.50, 0.36, 0.17), (0.96, 0.88, 0.66), 0.30), "sinigang", some(SLICE, 6, 0.95, 11) + some(["chunk0", "chunk3"], 2, 1.1, 5, sat=0.8) + some(TOMATO, 2, 0.8, 6) + sitaws(7) + kangkongs(5) + chilies(1, False, 0.8, 0.058), 0.13, soup=True, tgap=0.56)

def soak(p, spots, size, **look):
    """Shrimp lying in the bowl before anything is poured, so the liquid covers most of each and only a back, a head or a tail shows.
    spots: x, y, turn, the share that is under the liquid, tilt."""
    out = []
    for i, (x, y, turn, under, tx, ty) in enumerate(spots):
        o = scan("shrimp_curled", size * (1 + 0.07 * math.sin(i * 2.3)), i % 2 == 1, **{**dict(gloss=0.50, gain=1.42, gamma=1.08, sat=1.26, hue=0.520, tint=(1.0, 0.86, 0.60)), **look}); o.rotation_euler = (tx, ty, turn); bpy.context.view_layer.update()
        o.location = (x, y, p.z - float(np.percentile([(o.matrix_world @ v.co).z for v in o.data.vertices], 100 * under))); out.append(o)
    bpy.context.view_layer.update(); p.items += out; p.solid += out; return out

@dish("sinigang-na-hipon", wood=DARK, steam=50)
def _():
    p = Pot("sage"); p.fill([(some(TOMATO, 5, 0.85, 3), 0.6)], "r5_hipon", 0.13, spread=0.75)
    soak(p, ((-0.50, -0.42, 0.4, 0.46, 0.08, -0.10), (0.28, -0.56, 2.3, 0.52, -0.10, 0.08), (0.74, 0.08, 4.0, 0.48, 0.05, 0.12), (0.30, 0.56, 5.3, 0.55, -0.08, -0.08), (-0.42, 0.44, 1.3, 0.50, 0.10, 0.05), (0.08, 0.02, 0.2, 0.44, -0.06, 0.10)), 1.24)
    p.pour(broth_mat("hipon", (0.92, 0.54, 0.25), (1.0, 0.88, 0.66), 0.32, (1.0, 0.56, 0.16)), True); p.top(sitaws(5) + kangkongs(3) + onions(4) + chilies(1, False, 0.8, 0.058), "r6_hipon_top", 0.62, 0.95)

@dish("lomi", steam=46)
def _():
    p = Pot("slate"); m = seat(scan("noodles", 1.12, gloss=0.55, gain=0.98, sat=1.0, gamma=1.0, wet=(0.52, 0.31, 0.095), wet_to=p.z + 0.02), 0, 0, p.z, 0.3, 0.07); p.items.append(m); p.solid.append(m); p.pour(sauce_mat("lomi", (0.52, 0.31, 0.095), (0.74, 0.52, 0.22), 0.03, thickness=0.2))
    e = [scan("egg_half", 1.0, gloss=0.4, gain=1.0)]; e[0].location = (0.36, 0.34, p.z + 0.18); e[0].rotation_euler = (0.2, -0.15, 0.6); bpy.context.view_layer.update(); p.solid += e; p.items += e; p.top(some(CHUNK, 7, 0.72, 4) + some(KROP, 4, 0.72, 5, gain=0.95) + some(CAR, 4, 0.8, 2), "r2_lomi", 0.46); sprinkle("sc", ring(glossy_veg("sc", (0.10, 0.27, 0.02), (0.30, 0.48, 0.08)), 0.036, 0.014, 0.03), 40, 0.9, p.tree(), 6)

@dish("arroz-caldo", steam=55, wood=DARK, back="calamansi")
def _():
    p = Pot("cream"); p.pour(sauce_mat("lugaw", (0.72, 0.50, 0.165), (0.86, 0.70, 0.36), 0.07, bump=0.03, thickness=0.2)); g = tube("lgrain", [(0.075 * (i / 8 - 0.5), 0, 0) for i in range(9)], [0.018 * math.sqrt(max(0.05, 1 - (i / 4 - 1) ** 2)) for i in range(9)], food("lg", [(0.80, 0.62, 0.30), (0.90, 0.78, 0.50)], 4, 0.3, sss=0.5, coat=0.6), 8); sprinkle("lg", g, 1500, 1.2, p.tree(), 1, tilt=0.3, lift=0.001)
    it = [scan("egg_half", 1.12, gloss=0.4), scan("egg_half", 1.12, True, gloss=0.4), scan("bird1", 0.80, **BIRD_SOUP), scan("bird3", 0.90, True, **BIRD_SOUP)]
    for o, l, a in zip(it, ((-0.36, -0.22, 0.08), (0.10, 0.36, 0.08), (0.44, -0.20, 0.06), (-0.10, -0.55, 0.04)), (0.5, 2.3, 1.0, 2.6)): o.location = (l[0], l[1], p.z + l[2]); o.rotation_euler = (0.16, -0.08, a)
    bpy.context.view_layer.update(); p.items += it; p.solid += it; p.top(gingers(7), "r2_caldo", 0.4, 0.6); t = p.tree(); sprinkle("g", garlic_bits(), 110, 0.85, t, 4, lift=0.012); sprinkle("sc", ring(glossy_veg("sc", (0.10, 0.27, 0.02), (0.30, 0.48, 0.08)), 0.036, 0.014, 0.03), 46, 0.9, t, 6, lift=0.006)


@dish("ginisang-monggo", wood=DARK, steam=60)
def _():
    p = Pot("rust"); p.pour(sauce_mat("monggo", (0.115, 0.078, 0.022), (0.25, 0.18, 0.06), 0.08, bump=0.05)); b = bean([(0.050, 0.060, 0.012), (0.125, 0.115, 0.028), (0.27, 0.21, 0.070)], 0.030); sprinkle("b", b, 900, 1.2, p.tree(), 1, tilt=1.5, lift=-0.016); p.top(some(SLICE, 6, 0.55, 3) + some(TOMATO, 4, 0.55, 4), "r2_monggo", 0.5, 0.75); t = p.tree(); sprinkle("b2", b, 260, 1.0, t, 9, tilt=1.5, lift=0.0); sprinkle("g", garlic_bits(), 40, 0.8, t, 4, lift=0.02); malunggay(p, 150, 0.85)


@dish("chicken-sopas", steam=42)
def _():
    p = Pot("sage"); p.pour(sauce_mat("sopas", (0.76, 0.60, 0.34), (0.88, 0.78, 0.56), 0.05, thickness=0.2)); sprinkle("mac", elbow(food("mac", [(0.80, 0.60, 0.28), (0.90, 0.75, 0.45)], 4, 0.25, sss=0.5, coat=0.4), 0.042), 210, 1.16, p.tree(), 2, tilt=0.4, lift=0.002)
    p.top(some(["breast", "bird1"], 4, 0.42, 3, **BIRD_SOUP) + hotdogs(8) + some(CAR, 7, 0.72, 4) + some(KROP, 5, 0.72, 5), "r2_sopas", 0.42)

@dish("ginisang-ampalaya", wood=DARK)
def _():
    p = Pot("white", 0.34); ring_ = [ampalaya(i) for i in range(5)]
    for m in {o.data.materials[0].name: o.data.materials[0] for o in ring_}.values(): brighter(m, 0.62, 0.86, (1.0, 0.96, 0.70)); next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Subsurface Weight"].default_value = 0.08
    amp = lambda n: [link(ring_[i % 5].copy()) for i in range(n)]; egg = lambda n, sd: some([f"scramble{i}" for i in range(4)], n, 0.92, sd, plain=(0.72, 0.52, 0.12), gain=0.95, sat=0.92)
    p.fill([(amp(24), 0.48), (egg(8, 2) + some(TOMATO, 4, 0.72, 3), 0.44)], "r2_ampalaya", 0.10, spread=0.76).pour(sauce_mat("amp_sauce", (0.24, 0.17, 0.04), (0.50, 0.40, 0.14), 0.04)); p.top(amp(6) + egg(4, 5) + onions(5) + some(SLICE, 4, 0.55, 6), "r2_ampalaya_top", 0.46)
    for o in ring_: bpy.data.objects.remove(o)

@dish("fruit-salad", wood=RED_WOOD, back="none")
def _():
    """Fruit cocktail under cream: every piece knife-cut and half coated, not a clean cube."""
    p = Pot("glass", 0.47); cr = (0.90, 0.83, 0.68); fr = lambda nm, st, amt=0.30, ss=0.35: food(nm, st, 4, 0.30, (12, 0.008), ss, (1, 0.7, 0.4), 0.07, 0.35, 0.18, cr, amt); C = lambda n, nm, st, r, am=0.32: (lambda m: many(n, lambda i: cut(m, r, 5, i, 0.56), 6))(fr(nm, st, am))
    it = C(17, "peach", [(0.72, 0.25, 0.025), (0.86, 0.42, 0.06)], (0.15, 0.12, 0.10)) + C(15, "pine", [(0.80, 0.54, 0.10), (0.90, 0.70, 0.24)], (0.13, 0.11, 0.09)) + C(14, "nata", [(0.80, 0.79, 0.70), (0.90, 0.89, 0.82)], (0.11, 0.10, 0.10), 0.35) + C(9, "pear", [(0.80, 0.72, 0.46), (0.90, 0.84, 0.62)], (0.13, 0.11, 0.09)) + C(8, "chz", [(0.80, 0.42, 0.05), (0.88, 0.54, 0.10)], (0.09, 0.09, 0.09), 0.4)
    ch = fr("cherry", [(0.42, 0.008, 0.010), (0.60, 0.022, 0.018)], 0.30, 0.2); gp = fr("grape", [(0.28, 0.40, 0.10), (0.46, 0.56, 0.20)], 0.35); it += many(8, lambda i: pebble("cherry", ch, 0.090, 0.10, i)) + many(9, lambda i: pebble("grape", gp, 0.090, 0.08, i, 3, (1.3, 1, 1))); random.Random(3).shuffle(it)
    p.fill([(it, 0.28)], "r2_fruit", 0.035, spread=0.80, faces=40); p.pour(sauce_mat("cream", (0.84, 0.76, 0.60), (0.92, 0.88, 0.78), 0.07, thickness=0.2), men=0.06); drip = sauce_mat("cream_drip", (0.86, 0.79, 0.64), (0.93, 0.89, 0.79), 0.06); sprinkle("drip", pebble("drip", drip, 0.060, 0.35, 2, 3, (1.7, 1.1, 0.22)), 16, 0.80, p.tree(), 8, tilt=0.2, sc=(0.4, 1.2), lift=0.0)

@dish("daing-na-bangus", cam="plate", wood=DARK)
def _():
    p = Plate(1.5, True, 1.32); o = butterfly_bangus(2.7, 0.66); o.location = (-0.05, -0.12, 0.20); o.rotation_euler = (0, 0, 0.16); bpy.context.view_layer.update(); p.solid.append(o); p.items.append(o); sprinkle("g", garlic_bits(), 80, 0.62, p.tree(), 3, (-0.05, -0.12))
    lay(p, some(TOMATO, 4, 0.72, 3), ((-1.28, 0.66, 0.5), (-1.02, 0.80, 1.9), (-1.24, 0.94, 2.8), (-0.80, 0.90, 3.6))); dip((1.28, 0.86, 0.10), (0.20, 0.085, 0.024), (0.50, 0.27, 0.09), 0.42, (0.80, 0.62, 0.30))


def scan_skewer(gm, bm, seed=0, pieces=7):
    """bbq.skewer with real grilled meat threaded on it, glazed and charred at the edges."""
    r = random.Random(seed * 7 + 1); parts = [tube("stick", [(x, 0, 0.004 * math.sin(x * 3 + seed)) for x in np.linspace(-1.15, 1.66, 30)], [0.020] * 27 + [0.016, 0.010, 0.002], bm, 12)]; x = 0.14; meat_ = []
    for i in range(8):
        o = scan(r.choice(("chunk0", "chunk1", "chunk2", "chunk6", "chunk3", "bird2", "glaze1")), 1.0, r.random() < 0.5, gloss=0.50, gain=r.choice((0.62, 0.80, 0.95)), sat=1.12, gamma=1.35, hue=0.492, tint=(1.0, 0.66, 0.46)); d = o.dimensions; k = r.uniform(0.40, 0.47) / max(d.x, d.y); o.data.transform(Matrix.Translation((x, r.uniform(-0.03, 0.03), 0)) @ Euler((r.uniform(-0.28, 0.28), r.uniform(-0.18, 0.18), r.uniform(-0.6, 0.6) + 1.57)).to_matrix().to_4x4() @ Matrix.Diagonal((k, k * 0.82, min(k * 1.2, 0.21 / max(d.z, 0.01)), 1))); meat_.append(o); x += 0.178
    return join(meat_ + parts)


def barbecue():
    import bbq
    bbq.skewer = scan_skewer; sk, cm = bbq.build(); bbq.light(); return sk, cm


# ---------------------------------------------------------------- noodles
def heap(p, name, size, sink, turn=0.0, z=0.085, squash=(1, 1, 1), **look):
    """A whole scanned helping on a plate."""
    m = scan(name, size, **look); m.data.transform(Matrix.Diagonal((*squash, 1))); seat(m, 0, 0, z, turn, sink); p.items.append(m); p.solid.append(m); return m


def lay(p, objs, spots):
    """Set garnish by hand on whatever lies below it."""
    for o, (x, y, turn) in zip(objs, spots):
        t = bvh(p.solid); hit = t.ray_cast(Vector((x, y, 5)), Vector((0, 0, -1)))[0]; low = min(v.co.z for v in o.data.vertices); o.location = (x, y, (hit.z if hit else 0.1) - low - 0.035); o.rotation_euler = (0.06 * math.sin(turn * 5), 0.06 * math.cos(turn * 7), turn); bpy.context.view_layer.update(); p.solid.append(o); p.items.append(o)


def toss(p, key, seed):
    """Loose toppings over the noodles, all scanned but the shredded carrot and beans."""
    st = lambda nm, col, k, r: many(k, lambda i: stick(food(nm, col, coat=0.2), 0.34, r, 0.05, i), 5)
    it = [(some(SLICE, 6, 0.58, seed, gamma=1.15) + some(KROP, 6, 0.60, seed + 1, gain=0.98) + some(["prawn1"], 3, 0.54, seed + 2, gain=1.12, tint=(1.0, 0.86, 0.68)), 0.40), (st("cs", CARROT, 14, 0.018) + st("bn", [(0.09, 0.20, 0.03), (0.18, 0.32, 0.06)], 7, 0.021), 0.36)]
    p.R = 1.05; p.fill(it, key, 0.42, 0.60, 0.25, 0.75, damp=(0.9, 0.98), friction=3.0, seed=seed); sprinkle("sc", ring(glossy_veg("sc", (0.10, 0.27, 0.02), (0.30, 0.48, 0.08)), 0.036, 0.014, 0.03), 26, 0.95, p.tree(), 6)

@dish("pancit-canton", cam="oval", back="calamansi")
def _():
    """The scan gives the natural tumble; modelled strands woven through it keep it sharp up close."""
    p = Plate(1.52, oval=1.25); heap(p, "canton_plate", 1.0, 0.02, 0.1, squash=(1, 1.22, 0.78), unred=(0.42, 0.22, 0.07), gloss=0.25, gain=1.05, sat=1.05, gamma=1.0, hue=0.505, tint=(1.0, 0.95, 0.76))
    n = noodles("canton", food("canton", [(0.40, 0.17, 0.030), (0.60, 0.31, 0.070), (0.74, 0.46, 0.14)], 5, 0.38, coat=0.25, sss=0.25), 1.22, 0.46, 210, 0.024, 2.4, 0.06, 5, weave=0.07); p.solid.append(n); toss(p, "r4_canton", 3); calamansis([(1.32, -0.62, 0.26, True), (1.52, -0.30, 0.28, True)])

@dish("pancit-bihon", cam="oval", wood=DARK, back="calamansi", flip=True)
def _():
    p = Plate(1.52, oval=1.25); heap(p, "bihon_plate", 1.0, 0.02, 1.7, squash=(1, 1.08, 0.78), gloss=0.25, gain=1.30, sat=0.92, gamma=0.92, tint=(1.0, 0.92, 0.72))
    n = noodles("bihon", food("bihon", [(0.46, 0.23, 0.065), (0.66, 0.40, 0.15), (0.80, 0.58, 0.29)], 5, 0.38, coat=0.2, sss=0.45), 1.20, 0.44, 620, 0.0118, 2.4, 0.06, 6, weave=0.06); p.solid.append(n); toss(p, "r4_bihon", 8); calamansis([(-1.36, -0.56, 0.26, True), (-1.52, -0.22, 0.28, True)])


# ---------------------------------------------------------------- stir-fries and sizzling plates
@dish("chop-suey", steam=44)
def _():
    p = Pot("white", 0.36); p.fill([(some(KROP, 7, 0.95, 1, gain=0.98) + some(LEAVES, 4, 0.60, 6, sat=0.75, gain=0.82, tint=(0.95, 1.0, 0.75)) + sayotes(4), 0.52), (some(["cauli0", "cauli1"], 6, 0.95, 2, gain=0.95) + some(CAR, 7, 0.95, 3) + some(SLICE, 3, 0.62, 4), 0.44)], "r2_chop", 0.10).pour(sauce_mat("gravy", (0.27, 0.145, 0.040), (0.52, 0.33, 0.12), 0.03, thickness=0.2)); p.top(some(KROP, 3, 0.85, 7, gain=0.98) + some(["cauli0", "cauli1"], 4, 0.9, 8, gain=0.95) + peppers(5) + peppers(4, GREEN) + some(CAR, 3, 0.9, 9) + some(["prawn1"], 3, 0.62, 3, gain=1.1), "r2_chop_top", 0.46)

@dish("bistek-tagalog", cam="plate")
def _():
    p = Plate(1.6, oval=1.15); heap(p, "beef_onions", 1.0, 0.02, 0.4, z=0.075, squash=(1.10, 1.04, 0.55), gloss=0.24, gain=0.95, sat=1.0, gamma=1.10, tint=(1.0, 0.88, 0.74), depth=0.010); p.puddle(sauce_mat("bstk_sauce", (0.030, 0.010, 0.003), (0.19, 0.070, 0.014)), 1.10, 0.105, 1.18)
    w = food("ringw", ONION, 3, 0.2, (8, 0.004), 0.55, (1, 0.95, 0.8), 0.06, 0.3); lay(p, many(9, lambda i: ring(w, 0.15 + 0.026 * i, 0.024, 0.045, i), 6), ((-0.30, 0.22, 0.2), (0.32, 0.10, 1.0), (-0.05, -0.30, 2.0), (0.10, 0.34, 0.6), (-0.52, -0.12, 1.4), (0.50, -0.26, 0.4), (-0.20, 0.02, 2.4), (0.20, -0.08, 1.8), (0.02, 0.10, 0.9))); calamansis([(1.42, -0.50, 0.24, True)])

@dish("beef-tapa", cam="plate", wood=DARK, back="none")
def _():
    p = Plate(1.68); r = scan("rice_plate", 1.0, gloss=0.12, plain=(0.72, 0.71, 0.66), sat=0.5, gain=0.96, gamma=0.75, depth=0.010); seat(r, -0.60, 0.32, 0.075, 0.5, 0.02); p.solid.append(r); grains(r, 1500, 0.66, -0.60, 0.32); sprinkle("gb", garlic_bits(), 46, 0.46, bvh([r]), 4, (-0.60, 0.32), lift=0.015)
    look = dict(gloss=0.22, sat=1.05, gamma=1.22, hue=0.495, tint=(1.0, 0.78, 0.62), depth=0.010)
    for k, fl, g, x, y, a, up in ((0.80, False, 0.80, 0.52, 0.42, 0.9, 0.0), (0.74, True, 0.72, 0.92, 0.10, 2.6, 0.02), (0.62, False, 0.90, 0.62, 0.02, 4.1, 0.10), (0.58, True, 0.84, 0.86, 0.42, 5.4, 0.13)): m = scan("tapa", k, fl, gain=g, **look); m.data.transform(Matrix.Diagonal((1.0, 0.72, 0.36, 1))); seat(m, x, y, 0.075 + up, a, 0.02); m.rotation_euler.x = 0.10 * math.sin(a * 3) * (up > 0); p.solid.append(m)
    e = scan("egg", 1.05, gloss=0.4, sat=1.22, hue=0.512, gamma=1.08, tint=(1, 1, 0.94)); e.data.transform(Matrix.Diagonal((1, 1, 0.42, 1))); lay(p, [e] + some(TOMATO, 2, 0.75, 3), ((0.06, -0.80, 0.4), (-0.98, -0.56, 0.6), (-0.78, -0.78, 1.6)))


def hot_plate(): sizzling_plate(); return bpy.data.objects["iron"]

@dish("pork-sisig", cam="plate", wood=DARK, back="calamansi", steam=70)
def _():
    p = Plate(1.1, ob=hot_plate(), h=lambda x, y: 0.13); c = core(food("sisc", [(0.20, 0.075, 0.022), (0.40, 0.19, 0.07)], 8, bump=(14, 0.06)), 0.92, 0.22, 0.13, sink=0.05); p.solid.append(c); side = brighter(belly_mat(), 1.1)
    bits_ = [scan(k, 0.17 / 0.45 * q, False, gloss=0.42, gain=g, gamma=1.15, tint=(1.0, 0.90, 0.74)) for k, q, g in (("chunk0", 0.9, 1.0), ("slice1", 0.62, 0.92), ("strip1", 0.8, 1.6), ("slice3", 0.60, 0.95), ("chunk4", 0.75, 0.9))] + [scan(f"chop{i}", 0.20, False, side, gloss=0.4, gain=1.05) for i in (0, 6)]
    for i, q in enumerate(bits_): mound(f"bits{i}", q, 120, 0.94, 0.27, 0.14, 0.10, 5 + i, tilt=0.9)
    t = bvh([c]); sprinkle("on", diced(ONION, "onion_bit", 0.036), 110, 0.88, t, 4, lift=0.10); sprinkle("cr", ring(glossy_veg("rr", (0.55, 0.012, 0.006), (0.72, 0.035, 0.008)), 0.036, 0.016, 0.03), 46, 0.9, t, 5, lift=0.12); sprinkle("cg", ring(glossy_veg("gg", (0.10, 0.27, 0.02), (0.24, 0.42, 0.05)), 0.036, 0.016, 0.03), 34, 0.9, t, 6, lift=0.12)
    e = scan("egg", 0.86, gloss=0.4, sat=1.22, hue=0.512, gamma=1.08, tint=(1, 1, 0.94)); e.data.transform(Matrix.Diagonal((1, 1, 0.5, 1))); e.location = (0.02, 0.0, 0.49); calamansis([(0.98, -0.52, 0.31, True), (-1.02, -0.42, 0.31, True)])

@dish("tokwa-sisig", cam="plate", back="chili", flip=True)
def _():
    p = Plate(1.1, ob=hot_plate(), h=lambda x, y: 0.13); side = food("tofu_side", [(0.70, 0.48, 0.22), (0.84, 0.66, 0.38)], 7, 0.45, (20, 0.008), 0.3, coat=0.2); look = dict(gloss=0.30, gain=0.98, sat=1.15, gamma=1.22, tint=(1.0, 0.86, 0.60)); p.puddle(sauce_mat("soy_glaze", (0.026, 0.008, 0.002), (0.17, 0.055, 0.010)), 0.98, 0.155, 1.18)
    p.fill([(some(TOFU, 24, 0.80, 2, **look) + [scan("fried_tofu", 0.52, i % 2 == 1, side, **look) for i in range(8)], 0.31)], "r2_tokwa", spread=0.72, z=0.4, faces=40); t = p.tree(); sprinkle("on", diced(ONION, "onion_bit", 0.038), 80, 0.92, t, 4, lift=0.02); sprinkle("g", garlic_bits(), 60, 0.9, t, 5, lift=0.02); sprinkle("cg", ring(glossy_veg("gg", (0.10, 0.27, 0.02), (0.24, 0.42, 0.05)), 0.036, 0.016, 0.03), 34, 0.9, t, 6, lift=0.02); sprinkle("cr", ring(glossy_veg("rr", (0.55, 0.012, 0.006), (0.72, 0.035, 0.008)), 0.036, 0.016, 0.03), 26, 0.9, t, 7, lift=0.02)


# ---------------------------------------------------------------- fish, and rolls for merienda
@dish("pritong-galunggong", cam="plate")
def _():
    p = Plate(1.5, True, 1.32); look = dict(gloss=0.34, gain=1.0, gamma=1.12, plain=(0.42, 0.22, 0.05), tint=(1.0, 0.92, 0.74)); f = [scan(f"scad{k}", z, fl, **look) for k, z, fl in ((0, 1.02, False), (3, 1.02, True), (3, 0.98, False), (0, 0.95, True))]; turn = (0.75, -0.18, 0.18, -0.75)
    for i, o in enumerate(f): o.location = ((-0.10, -0.62, 0.30), (0.04, -0.20, 0.32), (-0.05, 0.60, 0.34), (0.0, 0.20, 0.34))[i]; o.rotation_euler = (0, 0, turn[i] + (0.0, 0.05, -0.05, -0.16)[i])
    p.fill(f, "r2_galunggong", placed=True, faces=90, damp=(0.6, 0.85)); t = bvh([p.leaf]); c = (-1.22, 0.80); lay(p, some(TOMATO, 4, 0.70, 3), ((-1.38, 0.62, 0.5), (-1.08, 0.80, 1.9), (-1.34, 0.98, 2.8), (-1.22, 0.74, 3.9))); q = onions(4, 0.34); lay(p, q, ((-1.30, 0.80, 0.4), (-1.14, 0.92, 1.8), (-1.36, 0.70, 2.9), (-1.20, 0.66, 0.9))); dip((1.28, 0.86, 0.10), (0.17, 0.060, 0.014), (0.46, 0.22, 0.07), 0.42, (0.50, 0.02, 0.005))

@dish("escabeche", cam="plate", wood=DARK)
def _():
    p = Plate(1.6, oval=1.3); f = scan("seabass", 1.02, gloss=0.42, gain=1.0, gamma=1.08, tint=(1.0, 0.92, 0.78)); f.data.transform(Matrix.Diagonal((1, 1, 1.15, 1))); seat(f, 0, 0.06, 0.10, 0.08, 0.05); p.solid.append(f); p.items.append(f); p.puddle(sauce_mat("sweetsour", (0.26, 0.050, 0.008), (0.52, 0.17, 0.026), 0.025, thickness=0.15), 1.02, 0.12, 1.42)
    j = lambda col, nm, n: many(n, lambda i: stick(food(nm, col, coat=0.5, sss=0.35), 0.38, 0.018, 0.08, i), 5); it = j(CARROT, "jc", 20) + j(RED, "jr", 14) + j(GREEN, "jg", 10) + gingers(8) + onions(7); random.Random(2).shuffle(it); layer(it, 0.62, 0.85, 0.40, 3, 0.25)
    for o in it: o.location.x = o.location.x * 1.25 + 0.12; o.location.y = o.location.y * 0.50 - 0.05
    p.fill(it, "r2_escabeche_top", placed=True, faces=40, mass=0.004, damp=(0.75, 0.85))

@dish("turon", cam="plate", back="none")
def _():
    p = Plate(1.62, True); it = [scan(ROLL[(0, 2, 1, 2, 0, 1, 2, 0)[i]], 1.18, i % 3 == 1, gloss=0.90, gain=1.12, sat=1.08, gamma=1.40, hue=0.503, tint=(1.0, 0.84, 0.52)) for i in range(8)]
    for o in it: o.data.transform(Matrix.Diagonal((1.02, 1.22, 0.95, 1)))
    for i, o in enumerate(it): o.location = ((-0.78, 0, 0.32), (-0.26, 0.04, 0.32), (0.26, -0.02, 0.32), (0.78, 0.03, 0.32), (-0.52, 0.0, 0.70), (0.0, 0.05, 0.70), (0.52, -0.02, 0.70), (0.05, 0.0, 1.08))[i]; o.rotation_euler = (0, 0, 1.35 + 0.10 * math.sin(i * 2.3))
    p.fill(it, "r2_turon", placed=True, faces=90, damp=(0.6, 0.9)); sprinkle("cd", pebble("cd", sauce_mat("caramel", (0.20, 0.050, 0.005), (0.60, 0.25, 0.030), 0.03), 0.045, 0.2, 1, 3, (1.4, 1.2, 0.4)), 22, 1.05, bvh([p.leaf]), 3)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; os.makedirs(a[0], exist_ok=True)
    for i in a[4:]:
        try: photograph(i, os.path.join(a[0], i + ".png"), a[1], int(a[2]), int(a[3]))
        except Exception: traceback.print_exc()
