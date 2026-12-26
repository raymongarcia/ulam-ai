"""Every ulam that is not a scene of its own, described with the ingredients from its recipe in src/data/dishes.ts.
args: out_dir device samples size dish-id..."""
import sys, os, traceback; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import *

MENU = {}


def dish(id, cam="bowl", wood=("wood_table_worn", 0.085, 0.35, 0.75), back="rice", steam=None, flip=False, cloth=True):
    def keep(fn): MENU[id] = dict(fn=fn, cam=cam, wood=wood, back=back, steam=steam, flip=flip, cloth=cloth); return fn
    return keep


DARK, RED_WOOD = ("dark_wooden_planks", 0.10, 0.25, 0.95), ("wood_table_001", 0.075, 1.2, 0.8)
TOM, TOM2 = (0.165, 0.026, 0.005), (0.36, 0.088, 0.015)
COCO, COCO2 = (0.66, 0.55, 0.35), (0.82, 0.74, 0.54)


# shorthand for common cuts
def potatoes(n, sauce=None, s=1.0): m = flesh_mat("potato", [(0.56, 0.37, 0.115), (0.72, 0.53, 0.205), (0.83, 0.67, 0.33)], None, 0.7, sauce, 0.32); return many(n, lambda i: cut(m, (0.215 * s, 0.19 * s, 0.175 * s), 4, i, 0.60), 6)
def carrots(n, sauce=None, s=1.0): m = carrot_mat(sauce); return many(n, lambda i: carrot_cut(m, i, 0.118 * s, 0.25 * s), 6)
def coins(n, R=0.13): m = food("coin", CARROT, coat=0.6); return many(n, lambda i: disc(m, m, R, 0.055, i))
def peppers(n, col=RED, L_=0.44): m = pepper_flesh(col); return many(n, lambda i: pepper_strip(m, i, L_), 6)
def onions(n, L_=0.42): m = food("onion", ONION, 3, 0.22, (8, 0.004), 0.55, (1, 0.95, 0.8), 0.07, 0.6); return many(n, lambda i: ribbon(m, L_, 0.09, 0.022, 1.9, 0.2, 0.02, i, taper=0.6))
def gingers(n): m = food("ginger", [(0.66, 0.47, 0.16), (0.80, 0.64, 0.30)], coat=0.4); return many(n, lambda i: stick(m, 0.30, 0.018, 0.03, i))
def meat(n, col, w=0.24, d=0.20, h=0.17, sauce=None, samt=0.6): m = muscle("muscle", *col, 0.30, sauce, samt * 0.6); return many(n, lambda i: cut(m, (w * 1.22, d * 1.22, h * 1.22), 6, i, 0.73, 0.006, 0.034), 6)
def shreds(n, col=CHICK, L_=0.40): m = food("shred", col, 5, 0.42, (16, 0.02), 0.25, coat=0.3, stretch=(0.5, 3, 3)); return many(n, lambda i: ribbon(m, L_, 0.11, 0.055, 0.5, 0.3, 0.05, i, taper=0.4), 5)
def sayotes(n): m = flesh_mat("sayote", [(0.42, 0.50, 0.19), (0.60, 0.66, 0.33), (0.72, 0.76, 0.46)], ((0.20, 0.32, 0.06), (0.36, 0.48, 0.13)), 0.4, None, 0, 0.4, 0.4, (0.8, 1, 0.5)); return many(n, lambda i: cut(m, (0.30, 0.17, 0.15), 3, i, 0.50), 5)
def hotdogs(n): return many(n, lambda i: disc(food("hd_skin", [(0.50, 0.045, 0.018), (0.62, 0.080, 0.030)], coat=0.8), food("hd_face", [(0.66, 0.20, 0.115), (0.74, 0.28, 0.17)], 7, 0.3, coat=0.5), 0.098, 0.075, i))
def sitaws(n, L_=0.6): m = glossy_veg("sitaw", (0.060, 0.165, 0.016), (0.12, 0.26, 0.030), 0.22, 0.006, 0.15); return many(n, lambda i: S.sitaw(m, i, L_), 6)
def eggplants(n): a, b = S.eggplant_mats(); return many(n, lambda i: S.eggplant(a, b, i, 0.18, 0.12))
def tomatoes(n, R=0.25): a, b = S.tomato_mats(); return many(n, lambda i: S.tomato(a, b, i, R))
def chilies(n, red=True, L_=0.55, R=0.045):
    a = glossy_veg("chili_red", (0.55, 0.012, 0.006), (0.72, 0.035, 0.008)) if red else glossy_veg("chili_grn", (0.10, 0.27, 0.02), (0.24, 0.42, 0.05)); st = glossy_veg("chili_stem", (0.10, 0.22, 0.02), (0.20, 0.32, 0.05), 0.4)
    return many(n, lambda i: chili(a, st, L_, R, 0.12, i), 3)
def chicken(n_drum, n_thigh, col=CHICK, sauce=None, samt=0.6, s=0.86, turn=0.0):
    m = food("ckn", col, 3.0, 0.32, (11, 0.022), 0.10, (1, 0.7, 0.4), 0.05, 0.55, 0.12, sauce, samt); b = bone_mat(); out = [drumstick(m, b, i, 1.0) for i in range(n_drum)] + [thigh(m, i, 0.92) for i in range(n_thigh)]
    for o in out: o.data.transform(Matrix.Translation((-0.55, 0, 0)) if o.name.startswith("drum") else Matrix()); o.data.transform(Matrix.Scale(s, 4))
    # drumsticks lean in from the rim with their bones showing, thighs fill the middle
    for i, o in enumerate(out[:n_drum]): f = math.radians((203, 322, 78, 140)[i] + turn); o["pose"] = (0.62 * math.cos(f), 0.62 * math.sin(f), 0.30 + 0.05 * i, (0.3, -0.4, 0.2, 0.5)[i], 0.36, f + math.pi)
    for i, o in enumerate(out[n_drum:]): o["pose"] = ((-0.42, 0.42, 0.75, 0.1, 0.1, 0.6), (0.08, 0.02, 1.05, 0.2, 0.1, 2.2), (0.35, 0.30, 1.3, 0.1, 0.0, 1.2))[i]
    return out
def kangkongs(n): m = leaf_mat("kangkong", (0.016, 0.062, 0.008), (0.062, 0.150, 0.020), 0.42, (0.12, 0.22, 0.04), 13, 0.22, sheen=0.25); return many(n, lambda i: apply_mods(leaf("kang", m, 0.80, 0.29, 0.10, 0.04, i, thick=0.005)), 6)
def stems(n, L_=0.8): m = glossy_veg("kstem", (0.10, 0.24, 0.03), (0.20, 0.36, 0.06), 0.2, 0.004, 0.25); return many(n, lambda i: stick(m, L_, 0.030, 0.12, i, 14), 6)
def cabbages(n, L_=0.7): m = cabbage_mat(); return many(n, lambda i: cabbage(m, i, L_, L_ * 0.85), 5)
def diced(col, name, s=0.045): return block(name, s, s * 0.9, s * 0.8, food(name, col, 6, 0.25, sss=0.4, coat=0.6), 6, 16)
def malunggay(pot, n=150, R=0.95, seed=3): return sprinkle("malunggay", small_leaf(), n, pot.R * R, pot.tree(), seed)
def calamansis(spots, start=0):
    rind, face = citrus_rind(), citrus_face()
    for i, (x, y, z, half) in enumerate(spots):
        c = calamansi(rind, face if half else None, i + start); c.location = (x, y, z); c.rotation_euler = (0.5, -0.25 + 0.4 * (i % 2), i * 1.3) if half else (i, 0.4, i)
def cover(mat, R, H, z0, seed=1, lift=0.03, rag=0.22):
    """Sauce ladled over a mound: follows the dome, ragged at the edge."""
    V, F = [(0, 0, z0 + H + lift)], []; nr, na = 60, 150
    for i in range(1, nr + 1):
        for j in range(na):
            a = 2 * math.pi * j / na; f = i / nr; Rm = R * (1 + rag * noise.noise(Vector((math.cos(a) * 1.8, math.sin(a) * 1.8, seed))) + 0.08 * noise.noise(Vector((math.cos(a) * 6, math.sin(a) * 6, seed)))); r = Rm * f; x, y = r * math.cos(a), r * math.sin(a)
            V.append((x, y, z0 + H * max(0, 1 - (r / 1.15) ** 2) ** 0.75 + lift * (1 - f ** 6) - 0.05 * f ** 8 + 0.035 * noise.noise(Vector((x * 4, y * 4, seed))) + 0.015 * noise.noise(Vector((x * 11, y * 11, seed)))))
    F = [(0, 1 + j, 1 + (j + 1) % na) for j in range(na)] + [(1 + i * na + j, 1 + (i + 1) * na + j, 1 + (i + 1) * na + (j + 1) % na, 1 + i * na + (j + 1) % na) for i in range(nr - 1) for j in range(na)]
    return mesh_obj("cover", V, F, mat)


# ---------------------------------------------------------------- stews and braises
@dish("ginisang-sardinas", wood=DARK)
def _():
    p = Pot("cream"); f = many(7, lambda i: fish("silver", 1.9, 0.20, 0.13, i, 0.26, 0.74, (), 0.02, fins=False), 4)
    p.fill([(f, 0.62), (tomatoes(4, 0.22), 0.5)], "sardinas", 0.20).pour(sauce_mat("sardine_sauce", TOM, TOM2)); p.top(onions(7) + peppers(4) + peppers(3, GREEN), "sardinas_top", 0.44); sprinkle("g", garlic_bits(), 26, 0.9, p.tree())

@dish("ginataang-kalabasa", back="leaf")
def _():
    p = Pot("slate"); m = flesh_mat("squash", [(0.62, 0.215, 0.010), (0.80, 0.33, 0.020), (0.88, 0.45, 0.055)], ((0.014, 0.042, 0.008), (0.075, 0.125, 0.026)), 0.6, (0.80, 0.58, 0.28), 0.25); sh = many(6, lambda i: shrimp(i, 1.0), 3)
    p.fill([(many(17, lambda i: cut(m, (0.25, 0.21, 0.19), 6, i, 0.52), 6), 0.48)], "kalabasa", 0.20).pour(sauce_mat("kal_sauce", (0.74, 0.44, 0.13), (0.86, 0.66, 0.34), 0.09)); p.top(sh, "kalabasa_top", 0.74, 0.66, 0.06); malunggay(p, 110)

@dish("pinakbet", wood=DARK)
def _():
    p = Pot("clay", 0.52); m = flesh_mat("squash", [(0.62, 0.215, 0.010), (0.80, 0.33, 0.020), (0.88, 0.45, 0.055)], ((0.014, 0.042, 0.008), (0.075, 0.125, 0.026)), 0.6, (0.15, 0.055, 0.015), 0.25)
    p.fill([(many(9, lambda i: cut(m, (0.25, 0.20, 0.18), 6, i, 0.52), 6) + meat(6, PORKB, 0.19, 0.16, 0.14), 0.48), (eggplants(6) + tomatoes(4), 0.52)], "pinakbet", 0.18).pour(sauce_mat("bagoong_sauce", (0.13, 0.048, 0.014), (0.34, 0.16, 0.05))); p.top(sitaws(12), "pinakbet_top", 0.40)

@dish("pork-menudo")
def _():
    p = Pot("cream"); c = (0.24, 0.044, 0.007)
    p.fill([(meat(13, PORKB, 0.17, 0.15, 0.13, c, 0.8) + potatoes(9, c, 0.86) + carrots(8, c), 0.40), (hotdogs(8), 0.36)], "menudo", 0.18).pour(sauce_mat("menudo_sauce", TOM, TOM2)); p.top(peppers(6) + peppers(3, GREEN), "menudo_top", 0.46)

@dish("beef-kaldereta", wood=DARK, steam=40)
def _():
    p = Pot("rust"); c = (0.24, 0.045, 0.008)
    p.fill([(meat(9, BEEF, 0.26, 0.21, 0.18, c, 0.5), 0.56), (potatoes(6, c) + carrots(6, c), 0.44)], "kaldereta", 0.20).pour(sauce_mat("kald_sauce", (0.115, 0.020, 0.004), (0.30, 0.072, 0.012))); p.top(peppers(5) + peppers(3, GREEN) + chilies(2), "kaldereta_top", 0.5); sprinkle("ch", cheese(), 60, 0.6, p.tree(), 4)

@dish("chicken-afritada")
def _():
    p = Pot("white"); c = (0.27, 0.058, 0.009)
    p.fill([(chicken(3, 2, [(0.26, 0.080, 0.020), (0.44, 0.175, 0.045), (0.60, 0.31, 0.095)], c, 0.85), 0.86), (carrots(7, c) + potatoes(7, c), 0.44)], "afritada", 0.22, seed=8).pour(sauce_mat("afr_sauce", (0.20, 0.034, 0.006), (0.42, 0.115, 0.020))); p.top(peppers(5) + peppers(4, GREEN), "afritada_top", 0.5)

@dish("chicken-curry", wood=DARK, steam=52)
def _():
    p = Pot("ink"); c = (0.72, 0.40, 0.035)
    p.fill([(chicken(3, 2, [(0.42, 0.20, 0.025), (0.60, 0.34, 0.055), (0.74, 0.49, 0.12)], c, 0.8, turn=-52), 0.86), (potatoes(7, c) + carrots(6), 0.44)], "curry", 0.22, seed=21).pour(sauce_mat("curry_sauce", (0.56, 0.285, 0.022), (0.78, 0.50, 0.09), 0.06)); p.top(peppers(4) + peppers(4, GREEN), "curry_top", 0.5)

@dish("ginataang-manok", back="leaf")
def _():
    p = Pot("sage"); p.fill([(chicken(3, 2, sauce=(0.84, 0.74, 0.52), samt=0.5), 0.86), (sayotes(6), 0.5)], "gmanok", 0.22).pour(sauce_mat("gata", COCO, COCO2, 0.10)); p.top(gingers(7), "gmanok_top", 0.4); malunggay(p, 140)

@dish("bicol-express", wood=DARK, back="chili")
def _():
    p = Pot("ink"); c = (0.70, 0.52, 0.28)
    p.fill([(meat(22, PORKB, 0.20, 0.16, 0.14, c, 0.6), 0.44)], "bicol", 0.20).pour(sauce_mat("bicol_sauce", (0.60, 0.40, 0.18), (0.80, 0.64, 0.40), 0.08, fleck=(0.50, 0.03, 0.006))); r = glossy_veg("rr", (0.55, 0.012, 0.006), (0.72, 0.035, 0.008)); g = glossy_veg("gg", (0.10, 0.27, 0.02), (0.24, 0.42, 0.05))
    p.top(chilies(5, False, 0.62, 0.05) + chilies(4, True, 0.42, 0.036), "bicol_top", 0.46); t = p.tree(); sprinkle("cr", ring(r, 0.036, 0.016, 0.03), 46, 1.0, t, 5); sprinkle("cg", ring(g, 0.045, 0.018, 0.03), 34, 1.0, t, 6)

@dish("laing", back="chili")
def _():
    p = Pot("cream", 0.42); m = food("gabi", [(0.014, 0.030, 0.007), (0.036, 0.058, 0.014), (0.075, 0.095, 0.026)], 5, 0.42, (16, 0.02), 0.08, coat=0.5, sauce=(0.62, 0.54, 0.32), samt=0.75); g = food("gabi_core", [(0.014, 0.030, 0.008), (0.040, 0.066, 0.018)], 7, 0.4, (16, 0.05), coat=0.5)
    core(g, 1.0, 0.27, 0.40, sink=0.02); p.pour(sauce_mat("laing_cream", (0.46, 0.40, 0.20), (0.74, 0.67, 0.44), 0.08))
    mound("gabi", ribbon(m, 0.36, 0.15, 0.020, 0.7, 0.3, 0.07, 1, 14, 6, 0.4), 640, 1.02, 0.28, 0.45, 0.07, 3, tilt=0.28); p.solid.append(bpy.data.objects["core"])
    t = p.tree(); sprinkle("pk", cube(food("pk", PORKB, 5, 0.35, coat=0.5), 0.085, 0.07, 0.055)(1), 26, 0.92, t, 3, lift=0.085); sprinkle("cr", ring(glossy_veg("rr", (0.55, 0.012, 0.006), (0.72, 0.035, 0.008)), 0.036, 0.016, 0.03), 40, 0.95, t, 5, lift=0.10)
    blob_ = sauce_mat("cream_blob", (0.62, 0.54, 0.32), (0.82, 0.75, 0.54), 0.08); sprinkle("cb", pebble("cb", blob_, 0.085, 0.35, 2, 3, (1.7, 1.0, 0.35)), 38, 0.95, t, 8, tilt=0.15, sc=(0.5, 1.3), lift=0.065)
    for i, (x, y, a) in enumerate([(0.1, -0.1, 0.4), (-0.25, 0.2, 2.2)]): c = chilies(1)[0]; c.location = (x, y, 0.83); c.rotation_euler = (0, 0.05, a)

@dish("kare-kare", wood=DARK, back="bagoong")
def _():
    p = Pot("clay"); c = (0.44, 0.185, 0.032)
    p.fill([(meat(7, BEEF, 0.29, 0.24, 0.20, c, 0.7), 0.62), (eggplants(5), 0.5)], "karekare", 0.24).pour(sauce_mat("peanut", (0.42, 0.165, 0.024), (0.66, 0.33, 0.075), 0.12, bump=0.02)); p.top(sitaws(9) + [pechay(i, 0.95) for i in range(3)], "karekare_top", 0.5)

@dish("pork-giniling")
def _():
    p = Pot("slate", 0.40); c = (0.26, 0.046, 0.008); core(food("gcore", [(0.12, 0.030, 0.010), (0.28, 0.085, 0.026)], 9, coat=0.5, bump=(14, 0.05)), 1.12, 0.36, 0.34, sink=0.03); p.solid.append(bpy.data.objects["core"]); p.pour(sauce_mat("gin_sauce", (0.17, 0.030, 0.006), (0.36, 0.095, 0.017)))
    mound("gr", ground(sauce=c), 1500, 1.14, 0.38, 0.38, 0.06, 2); t = p.tree(); sprinkle("po", potatoes(1, c, 0.42)[0], 80, 1.02, t, 3, lift=0.095); sprinkle("ca", carrots(1, None, 0.50)[0], 70, 1.02, t, 4, lift=0.095); sprinkle("on", diced(ONION, "onion_bit", 0.03), 60, 1.0, t, 5, lift=0.10)

@dish("ginisang-monggo", wood=DARK, steam=60)
def _():
    p = Pot("rust"); p.pour(sauce_mat("monggo", (0.135, 0.092, 0.026), (0.28, 0.20, 0.07), 0.08, bump=0.03)); b = bean([(0.050, 0.060, 0.012), (0.125, 0.115, 0.028), (0.27, 0.21, 0.070)], 0.032)
    t = p.tree(); sprinkle("b", b, 1100, 1.2, t, 1, tilt=1.5, lift=-0.004); sprinkle("tm", diced(RED, "tomato_bit", 0.06), 26, 1.0, t, 2, lift=0.01); sprinkle("g", garlic_bits(), 40, 0.8, t, 4, lift=0.02); malunggay(p, 190, 0.8)

@dish("paksiw-na-bangus")
def _():
    p = Pot("white", 0.50); f = [fish("silver", 2.5, 0.42, 0.25, 1, 0.0, 0.36, (), 0.0), fish("silver", 2.5, 0.42, 0.25, 2, 0.38, 0.62, (), 0.0), fish("silver", 2.5, 0.42, 0.25, 3, 0.64, 1.0, (), 0.0)]
    for o, x in zip(f, (0.78, 0.0, -0.80)): o.data.transform(Matrix.Translation((x, 0, 0)))
    for o, l, a in zip(f, ((-0.45, -0.34, 1.0), (0.42, -0.42, 1.1), (0.12, 0.48, 1.2)), (0.35, 0.9, -0.25)): o.location = l; o.rotation_euler = (0.1, 0, a)
    sh = shelf(p.z, p.R, 0.20); body(sh, "PASSIVE", "MESH", friction=0.9); e = layer(eggplants(5), 0.95, 2.2, 0.55, 3, 0.4); drop(f + e, 50, "paksiw", 90, mass=0.05, friction=0.8, margin=0.0, damp=(0.6, 0.8)); bpy.data.objects.remove(sh); p.items += f + e; p.solid += f + e
    p.pour(broth_mat("vinegar", (0.52, 0.40, 0.20), (0.96, 0.90, 0.72), 0.30), True); p.top(gingers(10) + onions(5), "paksiw_top", 0.36); oil_drops(p.R - 0.05, p.z + 0.004, p.items, oil_mat((0.95, 0.78, 0.40)), 70)

@dish("adobong-kangkong")
def _():
    p = Pot("cream", 0.27); p.fill([(stems(20), 0.42)], "akang", 0.06, spread=0.6, flat=0.2).pour(sauce_mat("ak_sauce", (0.030, 0.010, 0.003), (0.20, 0.075, 0.014))); p.top(kangkongs(15) + stems(7), "akang_top", 0.52, 0.62, 0.3); sprinkle("g", garlic_bits(), 110, 0.95, p.tree(), 4, lift=0.015)


# ---------------------------------------------------------------- soups and porridge
@dish("tinolang-manok", wood=DARK, steam=64)
def _():
    p = Pot("white"); p.fill([(chicken(2, 3), 0.86), (sayotes(6), 0.5)], "tinola", 0.24).pour(broth_mat("tinola", (0.68, 0.46, 0.18), (0.97, 0.90, 0.68), 0.30), True); p.top(gingers(7), "tinola_top", 0.4); malunggay(p, 170); oil_drops(p.R - 0.05, p.z + 0.004, p.items, oil_mat((0.95, 0.75, 0.30)), 90)

@dish("nilagang-baka", steam=58)
def _():
    p = Pot("white"); p.fill([(meat(6, [(0.13, 0.060, 0.032), (0.24, 0.125, 0.070), (0.36, 0.21, 0.125)], 0.30, 0.24, 0.20), 0.66), (potatoes(5, None, 1.2), 0.5)], "nilaga", 0.24).pour(broth_mat("nilaga", (0.52, 0.38, 0.17), (0.97, 0.90, 0.70), 0.30), True); p.top(cabbages(5, 0.72) + [pechay(i, 1.0) for i in range(3)], "nilaga_top", 0.66); oil_drops(p.R - 0.05, p.z + 0.004, p.items, oil_mat((0.95, 0.78, 0.38)), 120)

@dish("sinigang-na-hipon", wood=DARK, steam=50)
def _():
    p = Pot("sage"); p.fill([(tomatoes(4), 0.6), (many(9, lambda i: shrimp(i, 1.08, True), 4), 0.74)], "hipon", 0.16, faces=60, flat=0.10, spread=0.72).pour(broth_mat("hipon", (0.50, 0.29, 0.11), (0.96, 0.85, 0.62), 0.32), True); p.top(sitaws(7) + kangkongs(5) + chilies(2, False, 0.8, 0.058), "hipon_top", 0.55); oil_drops(p.R - 0.05, p.z + 0.004, p.items, oil_mat((0.95, 0.62, 0.22)), 90)

@dish("lomi", steam=46)
def _():
    p = Pot("slate"); c = (0.52, 0.31, 0.095); noodles("miki", food("miki", [(0.78, 0.55, 0.20), (0.86, 0.66, 0.30)], 5, 0.25, sss=0.4, coat=0.7), 1.12, 0.20, 105, 0.042, 2.6, 0.36, 3, 0.10, 0.05); p.solid.append(bpy.data.objects["miki"])
    p.pour(sauce_mat("lomi", c, (0.74, 0.52, 0.22), 0.03, thickness=0.2)); p.items.append(bpy.data.objects["miki"]); p.top(meat(8, PORKB, 0.17, 0.14, 0.08) + coins(6) + cabbages(4, 0.5), "lomi_top", 0.48); eg = food("eggdrop", EGGY, 5, 0.3, sss=0.4); sprinkle("e", ribbon(eg, 0.24, 0.07, 0.014, 0.6, 0.3, 0.05, 2), 34, 1.05, p.tree(), 6)

@dish("chicken-sopas", steam=42)
def _():
    p = Pot("sage"); p.pour(sauce_mat("sopas", (0.76, 0.60, 0.34), (0.88, 0.78, 0.56), 0.05, thickness=0.2)); t = p.tree(); sprinkle("mac", elbow(food("mac", [(0.86, 0.68, 0.36), (0.92, 0.80, 0.52)], 4, 0.25, sss=0.5, coat=0.6), 0.046), 230, 1.16, t, 2, tilt=0.4, lift=0.008)
    p.top(shreds(9) + hotdogs(9) + coins(8, 0.11) + cabbages(3, 0.45), "sopas_top", 0.40)

@dish("arroz-caldo", steam=55, wood=DARK, back="calamansi")
def _():
    p = Pot("cream"); p.pour(sauce_mat("lugaw", (0.72, 0.50, 0.165), (0.86, 0.70, 0.36), 0.07, bump=0.03, thickness=0.2)); g = tube("lgrain", [(0.075 * (i / 8 - 0.5), 0, 0) for i in range(9)], [0.018 * math.sqrt(max(0.05, 1 - (i / 4 - 1) ** 2)) for i in range(9)], food("lg", [(0.80, 0.62, 0.30), (0.90, 0.78, 0.50)], 4, 0.3, sss=0.5, coat=0.6), 8)
    sprinkle("lg", g, 1500, 1.2, p.tree(), 1, tilt=0.3, lift=0.001); e = [egg_half(i, 1.05) for i in range(2)]; p.items += e
    for o, l, a in zip(e, ((-0.36, -0.10, 0.56), (0.12, 0.34, 0.56)), (0.5, 2.3)): o.location = l; o.rotation_euler = (0.22, -0.10, a)
    bpy.context.view_layer.update(); p.solid += e; p.top(shreds(8, CHICK, 0.46) + gingers(6), "caldo_top", 0.42, 0.62); sprinkle("g", garlic_bits(), 130, 0.85, p.tree(), 4, lift=0.012)

@dish("champorado", wood=RED_WOOD, back="none", steam=66)
def _():
    p = Pot("white"); p.pour(sauce_mat("choco", (0.040, 0.0125, 0.0050), (0.115, 0.042, 0.018), 0.06, bump=0.03)); m = food("cg", [(0.050, 0.017, 0.007), (0.10, 0.040, 0.018)], 4, 0.24, sss=0.2, coat=0.7); g = tube("cgrain", [(0.080 * (i / 8 - 0.5), 0, 0) for i in range(9)], [0.021 * math.sqrt(max(0.05, 1 - (i / 4 - 1) ** 2)) for i in range(9)], m, 8)
    sprinkle("cg", g, 1700, 1.2, p.tree(), 1, tilt=0.3, lift=0.002); mk = food("milk", [(0.88, 0.80, 0.66), (0.92, 0.87, 0.76)], 3, 0.10, (4, 0.003), 0.6, (1, 0.9, 0.7), 0.08, 0.7, 0.04); P = [Vector((0.10 + (0.06 + 0.0118 * i) * math.cos(i * 0.115 + 0.4), -0.02 + (0.06 + 0.0105 * i) * math.sin(i * 0.115 + 0.4), p.z + 0.020 + 0.006 * math.sin(i * 0.3))) for i in range(76)]
    tube("swirl", P, [0.052 * interp([0, 0.1, 0.8, 1], [1.5, 1, 0.8, 0.25], i / 75) * (1 + 0.16 * math.sin(i * 0.7)) for i in range(76)], mk, 16, squash=0.5)


# ---------------------------------------------------------------- noodles and salads
def pancit(noodle, R=1.15, H=0.42):
    """Oval plate of noodles. Toppings land on a plain dome: strands are far too fine to collide with."""
    p = Plate(1.52, oval=1.25); d = core(None, R, H + 0.02, 0.06, sink=0.0); d.name = "dome"; d.hide_render = True; p.solid.append(d); p.R = 1.2; return p

@dish("filipino-spaghetti", cam="plate", wood=RED_WOOD, back="none")
def _():
    p = Plate(1.62); n = noodles("spag", food("spag", [(0.80, 0.55, 0.20), (0.88, 0.67, 0.31)], 5, 0.28, sss=0.4, coat=0.55), 1.15, 0.42, 520, 0.021, 2.8, 0.06, 2); core(food("sc", POTATO), 1.0, 0.36, 0.03, sink=0.12)
    c = cover(sauce_mat("spag_sauce", (0.27, 0.026, 0.005), (0.46, 0.080, 0.012), 0.08, bump=0.03), 0.98, 0.42, 0.10, 2); p.solid += [n, c]; t = p.tree(); sprinkle("gr", ground(col=[(0.20, 0.045, 0.014), (0.36, 0.085, 0.026)]), 190, 0.90, t, 2, lift=0.02)
    hd = hotdogs(9); layer(hd, 0.6, 0.75, 0.42, 2, 0.3); p.fill(hd, "spag_hd", placed=True); sprinkle("ch", cheese(), 300, 0.48, p.tree(), 5, tilt=0.5, lift=0.03)

@dish("pancit-canton", cam="oval", back="calamansi")
def _():
    n = noodles("canton", food("canton", [(0.56, 0.27, 0.055), (0.72, 0.42, 0.11), (0.80, 0.53, 0.18)], 5, 0.28, coat=0.6, sss=0.25), 1.2, 0.44, 420, 0.027, 2.6, 0.06, 5); core(food("cc", [(0.40, 0.18, 0.04), (0.55, 0.28, 0.07)]), 1.05, 0.36, 0.03, sink=0.12); p = pancit(n)
    it = [(shreds(13, [(0.56, 0.32, 0.12), (0.74, 0.50, 0.25)]) + cabbages(7, 0.46), 0.40), (many(22, lambda i: stick(food("cs", CARROT, coat=0.6), 0.36, 0.020, 0.05, i), 5), 0.36)]; p.fill(it, "canton", 0.45, 0.60, 0.25, 0.56, damp=(0.9, 0.97), friction=3.0); calamansis([(1.32, -0.62, 0.26, True), (1.52, -0.30, 0.28, True)])

@dish("pancit-bihon", cam="oval", wood=DARK, back="calamansi", flip=True)
def _():
    n = noodles("bihon", food("bihon", [(0.56, 0.29, 0.085), (0.72, 0.46, 0.18), (0.82, 0.61, 0.32)], 5, 0.25, coat=0.6, sss=0.45), 1.2, 0.42, 1150, 0.0125, 2.6, 0.06, 6, weave=0.03); core(food("bc", [(0.50, 0.30, 0.10), (0.62, 0.42, 0.18)]), 1.05, 0.34, 0.03, sink=0.10); p = pancit(n)
    it = [(shreds(13) + cabbages(7, 0.46), 0.40), (many(22, lambda i: stick(food("cs", CARROT, coat=0.6), 0.36, 0.018, 0.05, i), 5), 0.36)]; p.fill(it, "bihon", 0.45, 0.60, 0.25, 0.56, damp=(0.9, 0.97), friction=3.0, seed=6); calamansis([(-1.36, -0.56, 0.26, True), (-1.52, -0.22, 0.28, True)])

@dish("fruit-salad", wood=RED_WOOD, back="none")
def _():
    p = Pot("glass", 0.47); jel = lambda nm, st, s_=0.4: food(nm, st, 3, 0.14, (7, 0.006), s_, (1, 0.7, 0.4), 0.09, 0.9, 0.05); cr = (0.90, 0.84, 0.70); C = lambda n, nm, st, w=0.115: many(n, cube(jel(nm, st), w, w * 0.95, w * 0.85, 4.5, 0.03))
    it = C(16, "peach", [(0.84, 0.34, 0.03), (0.92, 0.50, 0.08)], 0.135) + C(13, "pine", [(0.88, 0.62, 0.10), (0.93, 0.74, 0.22)], 0.12) + C(14, "nata", [(0.82, 0.82, 0.76), (0.90, 0.90, 0.86)]) + C(9, "chz", [(0.86, 0.50, 0.07), (0.90, 0.60, 0.13)], 0.095)
    ch = jel("cherry", [(0.56, 0.010, 0.012), (0.70, 0.030, 0.022)]); gp = jel("grape", [(0.36, 0.50, 0.12), (0.52, 0.64, 0.22)]); it += many(9, lambda i: pebble("cherry", ch, 0.115, 0.05, i)) + many(10, lambda i: pebble("grape", gp, 0.115, 0.05, i, 3, (1.25, 1, 1)))
    random.Random(3).shuffle(it); p.fill([(it, 0.31)], "fruit", 0.16, spread=0.86, faces=40); p.pour(sauce_mat("cream", (0.84, 0.76, 0.60), (0.92, 0.88, 0.78), 0.07, thickness=0.2), men=0.05)

@dish("chicken-macaroni-salad", wood=DARK, back="none")
def _():
    p = Pot("sage", 0.44); m = food("smac", [(0.90, 0.73, 0.42), (0.95, 0.85, 0.60)], 3, 0.32, sss=0.5, coat=0.4, sauce=(0.95, 0.88, 0.68), samt=0.7); c = core(food("mcore", [(0.80, 0.70, 0.48), (0.88, 0.80, 0.62)], 4, 0.4, (9, 0.05), 0.4), 1.18, 0.44, 0.40, sink=0.06); p.solid.append(c)
    mound("mac", elbow(m, 0.046), 860, 1.06, 0.44, 0.48, 0.07, 2, tilt=0.8); t = p.tree(); sprinkle("cb", diced(CARROT, "carrot_bit", 0.055), 96, 1.0, t, 3, lift=0.165); sprinkle("cz", cheese(False), 72, 1.0, t, 4, lift=0.17); sprinkle("ck", shreds(1, CHICK, 0.26)[0], 40, 0.95, t, 5, lift=0.175)


# ---------------------------------------------------------------- stir-fries
@dish("chop-suey", steam=44)
def _():
    p = Pot("white", 0.36); p.fill([(cabbages(9, 0.62) + sayotes(7), 0.54), (shreds(9) + coins(12) + cabbages(4, 0.5), 0.44)], "chop", 0.10).pour(sauce_mat("gravy", (0.27, 0.145, 0.040), (0.52, 0.33, 0.12), 0.03, thickness=0.2)); p.top(cabbages(4, 0.5) + peppers(6) + peppers(4, GREEN) + coins(5), "chop_top", 0.46)

@dish("ginisang-ampalaya", wood=DARK)
def _():
    p = Pot("white", 0.34); eg = food("curd", EGGY, 6, 0.36, (10, 0.03), 0.35, (1, 0.7, 0.2), 0.05, 0.4)
    cd = many(13, lambda i: lump(blob("curd", [((random.Random(i * 5 + k).uniform(-.10, .10), random.Random(i * 7 + k).uniform(-.08, .08), 0), (0.12, 0.09, 0.055), (0, 0, k)) for k in range(3)], eg, 0.018, 3), [(0.05, 7), (0.02, 15)], i), 6)
    p.fill([(many(27, ampalaya, 5), 0.48), (cd + tomatoes(5, 0.22), 0.42)], "ampalaya", 0.12, spread=0.76).pour(sauce_mat("amp_sauce", (0.24, 0.17, 0.04), (0.50, 0.40, 0.14), 0.04)); p.top(many(7, lambda i: ampalaya(i + 9), 4) + onions(6), "ampalaya_top", 0.46)

@dish("bistek-tagalog", cam="plate")
def _():
    p = Plate(1.6, oval=1.15); m = food("bstk", [(0.055, 0.019, 0.009), (0.135, 0.052, 0.022), (0.25, 0.115, 0.054)], 5, 0.30, (15, 0.02), 0.08, coat=0.7, stretch=(0.6, 2.6, 2.6)); p.fill([(many(11, lambda i: ribbon(m, 0.80, 0.50, 0.055, 0.7, 0.15, 0.13, i, taper=0.35), 6), 0.62)], "bistek", spread=0.52, flat=0.25).puddle(sauce_mat("bstk_sauce", (0.030, 0.010, 0.003), (0.19, 0.070, 0.014)), 1.12, 0.10, 1.15)
    w = food("ringw", ONION, 3, 0.2, (8, 0.004), 0.55, (1, 0.95, 0.8), 0.06, 0.7); r = many(11, lambda i: ring(w, 0.17 + 0.03 * i, 0.030, 0.055, i), 6); layer(r, 0.62, 0.95, 0.50, 4, 0.25); p.fill(r, "bistek_on", placed=True, faces=200, mass=0.004, damp=(0.7, 0.8)); calamansis([(1.42, -0.50, 0.24, True)])

@dish("beef-tapa", cam="plate", wood=DARK, back="none")
def _():
    p = Plate(1.68); rice_mound((-0.62, 0.36, 0.055), 0.66, 0.46); m = food("tapa", [(0.055, 0.012, 0.005), (0.175, 0.040, 0.012), (0.33, 0.105, 0.034)], 5, 0.36, (15, 0.03), 0.06, coat=0.75, cr=0.15, stretch=(0.6, 2.6, 2.6)); it = many(13, lambda i: ribbon(m, 0.56, 0.30, 0.045, 0.8, 0.15, 0.10, i, taper=0.4), 6); layer(it, 0.42, 0.35, 0.46, 2, 0.4)
    for o in it: o.location.x += 0.68; o.location.y += 0.30
    p.fill(it, "tapa", placed=True); e = fried_egg(2, 0.52); e.location = (0.02, -0.72, 0.075); bpy.context.view_layer.update()
    d = lambda x, y: 0.055 + 0.46 * max(0, 1 - (math.hypot(x + 0.62, y - 0.36) / 0.66) ** 2) ** 0.72; g = garlic_bits(); rg = random.Random(4); X = []
    for _ in range(46): a, r = rg.random() * 6.28, 0.52 * math.sqrt(rg.random()); x, y = -0.62 + r * math.cos(a), 0.36 + r * math.sin(a); X.append((Vector((x, y, d(x, y) + 0.035)), Euler((rg.random(), rg.random(), rg.random() * 6)).to_quaternion(), rg.uniform(0.8, 1.2)))
    scatter("gb", g, X)


def sisig_bits(p, protos, n, R=0.98, H=0.30):
    for i, q in enumerate(protos): mound(f"bits{i}", q, n // len(protos), R, H, 0.15, 0.16, 5 + i, tilt=1.0)

@dish("pork-sisig", cam="plate", wood=DARK, back="calamansi", steam=70)
def _():
    sizzling_plate(); cr = lambda i, st: lump(block("bit", (0.075, 0.095, 0.055)[i - 1], (0.050, 0.042, 0.055)[i - 1], (0.034, 0.030, 0.040)[i - 1], food(f"sis{i}", st, 9, 0.42, (30, 0.03), 0.06, coat=0.22, cr=0.2), 12, 24), [(0.045, 9), (0.030, 22)], i); c = core(food("sisc", [(0.20, 0.075, 0.022), (0.40, 0.19, 0.07)], 8, bump=(14, 0.06)), 0.94, 0.28, 0.14, sink=0.05)
    sisig_bits(None, [cr(1, FRIED[1:]), cr(2, [(0.52, 0.25, 0.075), (0.70, 0.42, 0.16)]), cr(3, [(0.20, 0.070, 0.020), (0.38, 0.155, 0.048)])], 1500); t = bvh([c]); sprinkle("on", diced(ONION, "onion_bit", 0.036), 170, 0.9, t, 4, lift=0.115)
    sprinkle("cr", ring(glossy_veg("rr", (0.55, 0.012, 0.006), (0.72, 0.035, 0.008)), 0.036, 0.016, 0.03), 60, 0.92, t, 5, lift=0.13); sprinkle("cg", ring(glossy_veg("gg", (0.10, 0.27, 0.02), (0.24, 0.42, 0.05)), 0.036, 0.016, 0.03), 40, 0.92, t, 6, lift=0.13); e = fried_egg(4, 0.42); e.location = (0.02, 0.02, 0.53); calamansis([(0.98, -0.52, 0.31, True), (-1.02, -0.42, 0.31, True)])

@dish("tokwa-sisig", cam="plate", back="chili", flip=True)
def _():
    sizzling_plate(); ob = bpy.data.objects["iron"]; p = Plate(1.1, ob=ob, h=lambda x, y: 0.13); tf = food("tofu", [(0.74, 0.44, 0.13), (0.60, 0.28, 0.05), (0.40, 0.145, 0.020)], 4, 0.40, (22, 0.02), 0.15, coat=0.3, sauce=(0.10, 0.030, 0.006), samt=0.4)
    p.puddle(sauce_mat("soy_glaze", (0.026, 0.008, 0.002), (0.17, 0.055, 0.010)), 0.98, 0.155, 1.18); p.fill([(many(40, cube(tf, 0.115, 0.115, 0.105, 9, 0.03), 6), 0.31)], "tokwa", spread=0.72, z=0.4, faces=40); t = p.tree(); sprinkle("on", diced(ONION, "onion_bit", 0.038), 90, 0.92, t, 4, lift=0.02); sprinkle("g", garlic_bits(), 90, 0.9, t, 5, lift=0.02); q = onions(8, 0.36); layer(q, 0.6, 0.95, 0.42, 3, 0.3); p.fill(q, "tokwa_on", placed=True, mass=0.004)


# ---------------------------------------------------------------- fried, grilled and plated
@dish("tortang-talong", cam="plate", wood=RED_WOOD)
def _():
    p = Plate(1.62, True); m = food("torta", [(0.80, 0.52, 0.11), (0.64, 0.31, 0.042), (0.38, 0.125, 0.016), (0.12, 0.032, 0.006)], 6.5, 0.44, (13, 0.060), 0.2, (1, 0.6, 0.2), 0.05, 0.4, 0.14); st = food("calyx", [(0.030, 0.090, 0.012), (0.085, 0.190, 0.026), (0.17, 0.28, 0.05)], 7, 0.5, (24, 0.02)); fl = food("talong", [(0.085, 0.120, 0.022), (0.21, 0.26, 0.055), (0.38, 0.40, 0.125)], 4.5, 0.36, (11, 0.045), 0.25, (0.7, 1, 0.3), 0.05, 0.5, stretch=(0.45, 7, 7)); out = []
    for i in range(3):
        a = block("torta", 0.84, 0.43, 0.070, m, 2.5, 60); lump(a, [(0.15, 1.7), (0.095, 4.2), (0.060, 9), (0.034, 18), (0.016, 36)], i); b = lump(block("flesh", 0.74, 0.22, 0.088, fl, 2.5, 40), [(0.07, 3), (0.040, 7, (0.25, 2.4, 2.4)), (0.022, 15, (0.2, 2.6, 2.6))], i + 5); b.data.transform(Matrix.Translation((0.02, 0, -0.012)))
        s_ = tube("stalk", bez((0.74, 0, 0), (0.92, 0.01, 0.02), (1.05, 0.03, 0.05), (1.22, 0.06, 0.07), 14), [0.10, 0.115, 0.10, 0.075, 0.055, 0.046] + [0.040] * 7 + [0.046], st, 18); out.append(join([a, b, s_])); out[-1].location = ((-0.10, -0.50, 0.35), (-0.02, 0.44, 0.45), (0.02, -0.02, 0.85))[i]; out[-1].rotation_euler = (0, 0, (0.18, 0.05, -0.22)[i])
    p.fill(out, "torta", placed=True); sprinkle("g", garlic_bits(), 26, 0.9, p.tree(), 3); dip((1.12, 1.02, 0.10), (0.46, 0.022, 0.006), (0.62, 0.06, 0.010), 0.44)

@dish("lechon-kawali", cam="plate", back="none")
def _():
    p = Plate(1.62, True); bm = belly_mat(); it = many(13, lambda i: belly(bm, i), 8); p.fill([(it, 0.60)], "kawali", spread=0.46, flat=0.7); dip((1.12, 1.0, 0.10), (0.15, 0.050, 0.012), (0.40, 0.17, 0.05), 0.46, (0.50, 0.02, 0.005)); d = bvh([p.leaf]); sprinkle("g", garlic_bits(), 26, 1.1, d, 3)

@dish("daing-na-bangus", cam="plate", wood=DARK)
def _():
    p = Plate(1.5, True, 1.32); o = butterfly_bangus(2.7, 0.66); o.location = (-0.05, -0.12, 0.20); o.rotation_euler = (0, 0, 0.16); bpy.context.view_layer.update(); p.solid.append(o); sprinkle("g", garlic_bits(), 80, 0.62, p.tree(), 3, (-0.05, -0.12)); a, b = S.tomato_mats(); t = [disc(a, b, 0.24, 0.06, i) for i in range(4)]
    for i, q in enumerate(t): q.location = (-1.25 + 0.26 * i, 0.72 + 0.06 * i, 0.20 + 0.035 * i); q.rotation_euler = (0.18, -0.16, i)
    dip((1.28, 0.86, 0.10), (0.20, 0.085, 0.024), (0.50, 0.27, 0.09), 0.42, (0.80, 0.62, 0.30))

@dish("pritong-galunggong", cam="plate")
def _():
    p = Plate(1.5, True, 1.32); f = [fish("fried", 2.15, 0.215, 0.135, i, bend=0.05 + 0.03 * i) for i in range(4)]
    for i, o in enumerate(f): o.location = ((-0.10, -0.62, 0.35), (0.0, -0.12, 0.40), (-0.05, 0.36, 0.45), (0.05, 0.06, 0.85))[i]; o.rotation_euler = (0.05, 0, (0.10, 0.16, 0.08, -0.12)[i])
    p.fill(f, "galunggong", placed=True, faces=110); t = bvh([p.leaf]); c = (-1.22, 0.86); sprinkle("tm", diced(RED, "tomato_bit", 0.072), 46, 0.36, t, 2, c, 0.8, lift=0.06); sprinkle("tm2", diced(RED, "tomato_bit", 0.066), 26, 0.22, t, 7, c, 0.8, lift=0.15); sprinkle("on", diced(ONION, "onion_bit", 0.050), 46, 0.36, t, 3, c, 0.8, lift=0.13); dip((1.28, 0.86, 0.10), (0.17, 0.060, 0.014), (0.46, 0.22, 0.07), 0.42, (0.50, 0.02, 0.005))

@dish("escabeche", cam="plate", wood=DARK)
def _():
    p = Plate(1.6, oval=1.3); f = fish("fried", 2.5, 0.50, 0.24, 2, bend=0.03); f.location = (0, -0.02, 0.36); f.rotation_euler = (0, 0, 0.10); p.fill([f], "escabeche", placed=True, faces=150).puddle(sauce_mat("sweetsour", (0.26, 0.050, 0.008), (0.52, 0.17, 0.026), 0.025, thickness=0.15), 1.16, 0.11, 1.32)
    j = lambda col, nm, n: many(n, lambda i: stick(food(nm, col, coat=0.8, sss=0.35), 0.38, 0.018, 0.08, i), 5); it = j(CARROT, "jc", 20) + j(RED, "jr", 14) + j(GREEN, "jg", 10) + gingers(8) + onions(7); random.Random(2).shuffle(it); layer(it, 0.62, 0.85, 0.40, 3, 0.25)
    for o in it: o.location.x *= 1.25; o.location.y *= 0.62
    p.fill(it, "escabeche_top", placed=True, faces=40, mass=0.004, damp=(0.75, 0.85))

@dish("pinoy-fried-chicken", cam="plate", wood=RED_WOOD)
def _():
    p = Plate(1.62, True); m = crust_mat(); b = bone_mat(); it = [crusted(drumstick(m, b, i, 1.05), i) for i in range(4)] + [crusted(thigh(m, i, 0.95), i + 9) for i in range(2)]
    for o in it[:4]: o.data.transform(Matrix.Translation((-0.6, 0, 0)))
    for i, o in enumerate(it): o.location = ((-0.50, -0.45, 0.5), (0.45, -0.50, 0.5), (0.30, 0.35, 0.55), (0.0, -0.05, 1.25), (-0.55, 0.35, 0.55), (0.55, 0.0, 1.35))[i]; o.rotation_euler = (0.2 * i, 0.1, (0.6, 2.6, 3.9, 1.7, 0.3, 1.0)[i])
    p.fill(it, "fried", placed=True, faces=120); dip((1.14, 1.0, 0.10), (0.17, 0.062, 0.018), (0.36, 0.17, 0.06), 0.46); calamansis([(-1.10, 0.98, 0.30, True), (-0.86, 1.16, 0.32, True)])

@dish("turon", cam="plate", back="none")
def _():
    p = Plate(1.62, True); M = Mat("turon_wrap"); o = M.obj(); n = M.noise(o, 3.2, 6, 0.62, 0.8); col = M.ramp(n, [(0.28, (0.62, 0.27, 0.040)), (0.46, (0.44, 0.135, 0.014)), (0.62, (0.26, 0.058, 0.006)), (0.80, (0.10, 0.020, 0.003))])
    bb = M.bump(M.noise(M.scaled(o, (0.5, 2, 2)), 8, 5, 0.6), 0.030, 0.7); w = M.out(M.principled(base=col, rough=0.22, normal=bb, coat=1.0, coat_rough=0.05, coat_normal=M.bump(M.noise(o, 7, 4), 0.025, 0.6), sss=0.1, sss_r=(1, 0.4, 0.08), sss_s=0.05)); f = food("saba", [(0.80, 0.56, 0.17), (0.88, 0.69, 0.30)], 5, 0.3, (12, 0.01), 0.4, coat=0.5)
    it = [L.roll(w, f, i, 1.15, 0.185) for i in range(8)]
    for o_ in it: o_.data.transform(Matrix.Diagonal((1, 1.12, 0.74, 1)))
    layer(it[:4], 0.1, 0, 5, 1)
    for i, o_ in enumerate(it): o_.location = ((-0.75, 0, 0.35), (-0.25, 0.04, 0.35), (0.25, -0.02, 0.35), (0.75, 0.03, 0.35), (-0.5, 0.0, 0.75), (0.0, 0.05, 0.75), (0.5, -0.02, 0.75), (0.05, 0.0, 1.15))[i]; o_.rotation_euler = (0, 0, 1.35 + 0.12 * math.sin(i * 2.3))
    p.fill(it, "turon", placed=True); s_ = sauce_mat("caramel", (0.20, 0.050, 0.005), (0.60, 0.25, 0.030), 0.03); sprinkle("cd", pebble("cd", s_, 0.045, 0.2, 1, 3, (1.4, 1.2, 0.4)), 30, 1.15, bvh([p.leaf]), 3)

@dish("leche-flan", cam="plate", wood=DARK, back="none")
def _():
    p = Plate(1.6, oval=1.15); M = Mat("flan"); o = M.obj(); z = M.n("SeparateXYZ", {0: o}).outputs[2]; f = M.n("MapRange", {"Value": M.math("ADD", z, M.math("MULTIPLY", M.math("SUBTRACT", M.noise(o, 3.2, 3), 0.5), 0.16)), "From Min": 0.26, "From Max": 0.37})
    col = M.mix(f, M.mix(M.noise(o, 3, 4), (0.80, 0.47, 0.090), (0.88, 0.60, 0.17)), (0.19, 0.042, 0.004)); m = M.out(M.principled(base=col, rough=0.16, normal=M.bump(M.noise(o, 24, 4), 0.003, 0.5), sss=0.6, sss_r=(1, 0.55, 0.14), sss_s=0.16, coat=1.0, coat_rough=0.03))
    fl = lathe("flan", smooth_profile([(0.0, 0.42), (0.45, 0.42), (0.66, 0.415), (0.715, 0.385), (0.74, 0.32), (0.80, 0.05), (0.80, 0.0), (0, 0)], 9), m, 128); fl.data.transform(Matrix.Diagonal((1.42, 0.92, 1.12, 1))); fl.location = (0, 0.05, 0.05); lump(fl, [(0.02, 1.6)], 1); bpy.context.view_layer.update(); p.items.append(fl)
    p.puddle(sauce_mat("caramel", (0.085, 0.018, 0.002), (0.36, 0.110, 0.010), 0.02, thickness=0.15), 1.16, 0.085, 1.30)

@dish("pineapple-glazed-ham", cam="wide", wood=RED_WOOD, back="none")
def _():
    p = Plate(1.66, oval=1.3); banana_leaf(4.0, 3.0, 3, lambda x, y: p.h(x, y) + 0.016, radius=lambda a: 1.42 * 1.3 / math.hypot(math.cos(a), 1.3 * math.sin(a)))
    M = Mat("ham_glaze"); o = M.obj(); g = M.attr("groove").outputs["Fac"]; n = M.noise(o, 3, 6, 0.6, 0.5); col = M.ramp(n, [(0.28, (0.60, 0.21, 0.040)), (0.50, (0.44, 0.105, 0.016)), (0.74, (0.24, 0.042, 0.007))]); col = M.mix(g, col, (0.74, 0.34, 0.13)); m = M.out(M.principled(base=col, rough=0.26, normal=M.bump(M.noise(o, 12, 4), 0.012, 0.6), coat=1.0, coat_rough=0.06, sss=0.15, sss_r=(1, 0.4, 0.2), sss_s=0.06))
    F = Mat("ham_face"); q = F.obj(); r = F.attr("edge").outputs["Fac"]; k = F.noise(q, 3.4, 6, 0.6, 1.2); c2 = F.ramp(k, [(0.32, (0.60, 0.175, 0.130)), (0.52, (0.72, 0.27, 0.205)), (0.64, (0.80, 0.42, 0.33)), (0.70, (0.88, 0.70, 0.56))]); c2 = F.mix(F.ramp(r, [(0.86, 0.0), (0.90, 1.0)]), c2, (0.88, 0.70, 0.48)); c2 = F.mix(F.ramp(r, [(0.965, 0.0), (0.985, 1.0)]), c2, (0.36, 0.085, 0.014)); face = F.out(F.principled(base=c2, rough=0.24, normal=F.bump(k, 0.012, 0.6), sss=0.35, sss_r=(1, 0.4, 0.3), sss_s=0.06, coat=0.6, coat_rough=0.08))
    nx, na = 130, 200; V, G_, Fc = [], [], []; Lh = 1.55; sec = lambda a: (0.70 * (1 + 0.05 * math.sin(2 * a + 0.5)), 0.60)
    for i in range(nx):
        t = i / (nx - 1); rr = (1 - max(0, (t - 0.55) / 0.45) ** 2.6) ** 0.5 if t > 0.55 else 1.0
        for j in range(na):
            a = 2 * math.pi * j / na; ry, rz = sec(a); d1, d2 = t * 9.0 + a * 2.4, t * 9.0 - a * 2.4; gv = max(math.exp(-(((d1 + 0.5) % 1 - 0.5) / 0.055) ** 2), math.exp(-(((d2 + 0.5) % 1 - 0.5) / 0.055) ** 2)) * (rr > 0.35) * (math.sin(a) > -0.4); s_ = rr * (1 - 0.055 * gv) + 0.0; V.append((Lh * t, ry * s_ * math.cos(a), rz * s_ * math.sin(a))); G_.append(gv)
    Fc = [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(nx - 1) for j in range(na)]; b_ = mesh_obj("ham", V, Fc, m); b_.data.attributes.new("groove", "FLOAT", "POINT").data.foreach_set("value", G_)

    def slab(x0, th=0.0):
        vv, ff, ee = [], [], []; rings = [(f, x0) for f in np.linspace(0, 1, 26)] + ([(1.0, x0 + th * u) for u in (0.33, 0.66, 1.0)] + [(f, x0 + th) for f in np.linspace(1, 0, 26)][1:] if th else [])
        for f_, x in rings:
            for j in range(na): a = 2 * math.pi * j / na; ry, rz = sec(a); vv.append((x, ry * f_ * math.cos(a), rz * f_ * math.sin(a))); ee.append(f_)
        ff = [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(len(rings) - 1) for j in range(na)]; s_ = mesh_obj("slab", vv, ff, face); s_.data.attributes.new("edge", "FLOAT", "POINT").data.foreach_set("value", ee); return s_
    h = join([b_, slab(0.0)]); h.location = (-0.12, 0.28, 0.66); h.rotation_euler = (0, 0, 0.42)
    for i in range(3): s_ = slab(-0.04, 0.08); ph = 0.38 + 0.36 * i; s_.location = (-0.52 - 0.33 * i, 0.09 - 0.155 * i, 0.10 + 0.60 * math.cos(ph)); s_.rotation_euler = Euler((0, -ph, 0.42))
    pn = Mat("pine_ring"); o2 = pn.obj(); xy = pn.n("SeparateXYZ", {0: o2}); fb = pn.math("SINE", pn.math("MULTIPLY", pn.math("ARCTAN2", xy.outputs[1], xy.outputs[0]), 26.0)); pm = pn.out(pn.principled(base=pn.mix(pn.noise(o2, 6, 4), (0.86, 0.50, 0.035), (0.93, 0.68, 0.12)), rough=0.2, normal=pn.bump(fb, 0.02, 0.6), sss=0.5, sss_r=(1, 0.6, 0.1), sss_s=0.08, coat=0.9, coat_rough=0.06)); ch = food("cherry", [(0.50, 0.008, 0.010), (0.68, 0.025, 0.018)], 3, 0.1, (4, 0.003), 0.4, coat=1.0, cr=0.04)
    for x, y, z, rx, ry in ((0.95, -0.98, 0.17, 0, 0), (1.42, -0.62, 0.20, 0, 0.1), (0.42, -1.18, 0.17, 0.05, 0), (0.62, 0.02, 1.10, -0.62, 0.05), (1.02, 0.36, 1.02, -0.45, 0.45)): q_ = lump(lathe("pine", smooth_profile([(0.095, -0.045), (0.25, -0.05), (0.275, 0), (0.25, 0.05), (0.095, 0.045), (0.085, 0), (0.095, -0.045)], 5), pm, 64), [(0.02, 5)], x); q_.location = (x, y, z); q_.rotation_euler = (-rx * -1, ry, x * 3); c_ = pebble("cherry", ch, 0.085, 0.03, 1); c_.location = (x, y, z + 0.055) if z < 0.5 else (x, y - 0.03, z + 0.06)


# ---------------------------------------------------------------- setting
CAMS = {"bowl": ((-0.4, -4.7, 4.2), (0.0, 0.16, 0.50), 64, (0, -0.35, 0.62)), "plate": ((0.05, -4.9, 3.85), (0.03, 0.08, 0.26), 60, (0, -0.35, 0.42)), "oval": ((0.05, -4.9, 3.85), (0.03, 0.08, 0.26), 56, (0, -0.35, 0.42)), "wide": ((0.05, -5.1, 3.7), (0.02, 0.06, 0.42), 48, (0, -0.35, 0.60))}


def backdrop(kind, flip):
    k = -1 if flip else 1
    if kind == "rice": enamel_plate(1.35, (1.75 * k, 2.62, 0)); rice_mound((1.75 * k, 2.62, 0.05), 0.86, 0.58)
    if kind in ("calamansi", "rice"): calamansis([(-1.86 * k, 0.95, 0.16, False), (-1.62 * k, 1.36, 0.16, False)] + ([(-2.02 * k, 0.48, 0.17, True)] if kind == "calamansi" else []), 3)
    if kind == "chili":
        for i, (x, y, a) in enumerate(((-1.95, 0.75, 0.5), (-1.80, 1.10, 0.9), (-2.05, 1.30, 0.2))): c = chilies(1, i != 1, 0.5)[0]; c.location = (x * k, y, 0.05); c.rotation_euler = (0, 0, a)
        enamel_plate(1.35, (1.75 * k, 2.62, 0)); rice_mound((1.75 * k, 2.62, 0.05), 0.86, 0.58)
    if kind == "bagoong": dip((1.80 * k, 1.55, 0.0), (0.16, 0.030, 0.018), (0.34, 0.085, 0.045), 0.5); enamel_plate(1.35, (-1.7 * k, 2.75, 0)); rice_mound((-1.7 * k, 2.75, 0.05), 0.86, 0.58)
    if kind == "leaf": enamel_plate(1.35, (1.75 * k, 2.62, 0)); rice_mound((1.75 * k, 2.62, 0.05), 0.86, 0.58)


OILY = {"pork-menudo": (0.85, 0.30, 0.04), "beef-kaldereta": (0.80, 0.24, 0.03), "chicken-afritada": (0.85, 0.32, 0.05), "chicken-curry": (0.92, 0.62, 0.10), "ginisang-sardinas": (0.85, 0.32, 0.05), "kare-kare": (0.90, 0.48, 0.08),
        "bicol-express": (0.94, 0.78, 0.42), "ginataang-kalabasa": (0.94, 0.70, 0.28), "ginataang-manok": (0.95, 0.85, 0.55), "pinakbet": (0.75, 0.42, 0.12), "adobong-kangkong": (0.70, 0.35, 0.08), "chop-suey": (0.90, 0.70, 0.30)}


def dress(id):
    """Oil beads and floating bits on the sauces that have them."""
    p = getattr(Pot, "last", None)
    if id in OILY and p: bits(p, 60, 11, id not in ("chop-suey",)); oil_drops(p.R - 0.06, p.z + 0.006, p.items, oil_mat(OILY[id]), 120, 0.008, 0.050)


def shoot(id, path, dev, spp, size):
    Pot.last = None; d = MENU[id]; reset(sum(map(ord, id))); d["fn"](); stage(id + " built")
    t, sc, rot, br = d["wood"]; table(t, sc, rot, bright=br, coat=0.1); backdrop(d["back"], d["flip"])
    if d["cam"] == "bowl" and d["back"] in ("rice", "leaf", "chili", "calamansi"): banana_leaf(5.0, 3.2, 5).rotation_euler = (0, 0, -0.45 if d["flip"] else 0.40)
    k = -1 if d["flip"] else 1; world("warm_restaurant", 0.45, 2.2 if k > 0 else 0.6); area((-3.7 * k, 4.4, 4.5), (0, 0, 0.4), 1450, 3.8, (1.0, 0.89, 0.75)); area((4.5 * k, -1.8, 3.6), (0, 0, 0.4), 330, 4.5, (1.0, 0.94, 0.86))
    c, t, lens, f = CAMS[d["cam"]]; camera((c[0] * k, c[1], c[2]), t, lens, 7.0, f)
    if d["steam"] and os.path.isdir(os.path.join(os.path.dirname(ASSETS), "work", "steam")): steam_volume(os.path.join(os.path.dirname(ASSETS), "work", "steam"), d["steam"], (0.1 * k, 0.5, 0.45), 1.0, 1.7, 0.6 * k)
    dress(id); weather()
    use_device(dev); quality(spp, (size, size), threshold=0.045); render(path); stage(id + " rendered")


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; out, dev, spp, size = a[0], a[1], int(a[2]), int(a[3]); ids = a[4:] or list(MENU); bad = []
    for i in ids:
        if os.path.exists(os.path.join(out, i + ".png")): continue  # delete a picture to redo it
        try: shoot(i, os.path.join(out, i + ".png"), dev, spp, size)
        except Exception: traceback.print_exc(); bad.append(i)
    print("DONE", len(ids) - len(bad), "of", len(ids), "failed:", bad, flush=True)
