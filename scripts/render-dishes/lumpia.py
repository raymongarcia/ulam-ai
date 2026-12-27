"""Lumpiang Shanghai: finger-thin rolls tumbled onto a leaf-lined enamel plate by rigid-body physics."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *


def wrapper_mat():
    M = Mat("wrapper"); o = M.obj()
    n = M.noise(o, 3.2, 6, 0.62, 0.7)
    col = M.ramp(n, [(0.26, (0.80, 0.50, 0.155)), (0.44, (0.68, 0.345, 0.070)), (0.60, (0.50, 0.195, 0.028)), (0.78, (0.25, 0.070, 0.010))])
    blis = M.ramp(M.voronoi(M.n("VectorMath", {0: o, 1: M.n("TexNoise", {"Vector": o, "Scale": 9.0}).outputs[1]}, operation="ADD"), 17), [(0.0, 1.0), (0.55, 0.0)], "EASE")
    gate = M.ramp(M.noise(o, 4.5, 3), [(0.48, 0.0), (0.62, 1.0)])
    bl = M.math("MULTIPLY", blis, gate)
    col = M.mix(M.math("MULTIPLY", bl, 0.5), col, (0.62, 0.33, 0.085))
    x = M.math("ABSOLUTE", M.n("SeparateXYZ", {0: o}).outputs[0])
    col = M.mix(M.n("MapRange", {"Value": x, "From Min": 0.40, "From Max": 0.56, "To Max": 0.75}), col, (0.30, 0.090, 0.014))
    b = M.bump(bl, 0.022, 0.8)
    b = M.bump(M.noise(M.scaled(o, (0.5, 2, 2)), 8, 5, 0.6), 0.02, 0.6, b)
    b = M.bump(M.noise(o, 42, 4), 0.004, 0.7, b)
    return M.out(M.principled(base=col, rough=M.ramp(M.noise(o, 7), [(0.35, 0.26), (0.65, 0.48)]), normal=b, sss=0.04, sss_r=(1, 0.45, 0.12), sss_s=0.03, coat=0.22, coat_rough=0.22))


def filling_mat():
    M = Mat("filling"); o = M.obj()
    v = M.n("TexVoronoi", {"Vector": o, "Scale": 34}); cell = M.n("SeparateColor", {0: v.outputs["Color"]}).outputs[0]
    meat = M.mix(M.noise(o, 14, 5), (0.13, 0.050, 0.020), (0.38, 0.185, 0.085))
    col = M.mix(M.ramp(cell, [(0.80, 0.0), (0.81, 1.0)], "CONSTANT"), meat, (0.52, 0.13, 0.012))
    col = M.mix(M.ramp(cell, [(0.0, 1.0), (0.09, 0.0)], "CONSTANT"), col, (0.07, 0.13, 0.015))
    return M.out(M.principled(base=col, rough=0.3, normal=M.bump(v.outputs[0], 0.03, 0.9), sss=0.12, sss_r=(1, 0.5, 0.3), sss_s=0.03, coat=0.25, coat_rough=0.2))


def roll(mat, fill, seed=0, L=0.98, R=0.108):
    """Cut roll: spiral wrapper leaves a flap ledge down the side, filling shows at both ends."""
    r = random.Random(seed); n, seg = 70, 80
    verts, faces = [], []
    s0, s1 = r.uniform(-0.05, 0.05), r.uniform(-0.05, 0.05); bow = r.uniform(-0.03, 0.03)
    for i in range(n):
        t = i / (n - 1); x = -L / 2 + L * t
        k = 1 + 0.05 * math.exp(-min(t, 1 - t) * L / 0.03) - 0.05 * math.exp(-abs(min(t, 1 - t) * L - 0.10) / 0.05)
        flap = 0.55 + 0.35 * noise.noise(Vector((x * 1.6, seed, 0)))
        for j in range(seg):
            a = 2 * math.pi * j / seg
            f = ((a - flap) % (2 * math.pi)) / (2 * math.pi)
            rad = R * k * (1 + 0.11 * f - 0.05 + 0.10 * noise.noise(Vector((x * 2.2, math.cos(a), math.sin(a) + seed * 5)))
                           + 0.035 * noise.noise(Vector((x * 7, math.cos(a) * 3, math.sin(a) * 3 + seed * 5))))
            sl = (s0 * (1 - t) + s1 * t) * math.sin(a) + 0.012 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, seed + t))) * (1 if i in (0, n - 1) else 0)
            verts.append((x + sl, rad * math.cos(a) + bow * math.sin(math.pi * t), rad * math.sin(a) * 0.94))
    for i in range(n - 1):
        for j in range(seg):
            a, b = i * seg + j, i * seg + (j + 1) % seg
            faces.append((a, b, b + seg, a + seg))
    ob = mesh_obj("lumpia", verts, faces, mat)
    vs = [v.co.copy() for v in ob.data.vertices]
    parts = [ob]
    for end, sgn in ((0, 1), ((n - 1) * seg, -1)):
        ring = [vs[end + j] for j in range(seg)]; c = sum(ring, Vector()) / seg
        # lip of the wrapper, a step inward, then lumpy meat
        prof = [(1.0, 0.0), (0.93, 0.002), (0.915, 0.020), (0.90, 0.022), (0.80, 0.010), (0.66, 0.004), (0.5, 0.000), (0.34, 0.002), (0.17, 0.0), (0.02, 0.0)]
        V, F = [], []
        for q, (f, dx) in enumerate(prof):
            for j in range(seg):
                p = c + (ring[j] - c) * f; p.x += sgn * dx
                if q >= 4: p.x -= sgn * 0.040 * noise.noise(p * 22) - sgn * 0.008
                V.append(p)
        for q in range(len(prof) - 1):
            for j in range(seg):
                a, b = q * seg + j, q * seg + (j + 1) % seg
                F.append((a, a + seg, b + seg, b) if sgn == 1 else (a, b, b + seg, a + seg))
        cap = mesh_obj("cap", V, F, fill); cap.data.materials.append(mat)
        for p in cap.data.polygons:
            if p.index < seg * 3: p.material_index = 1
        parts.append(cap)
    return join(parts)


def small_bowl(loc, R=0.62):
    p = smooth_profile([(0, 0.05), (0.30, 0.055), (0.50, 0.17), (R - 0.02, 0.40), (R, 0.415), (R + 0.022, 0.40), (0.53, 0.15), (0.36, 0.02), (0.30, 0.0), (0, 0.0)], 8)
    b = lathe("dip", p, ceramic("celadon", (0.62, 0.68, 0.60), rough=0.14), 128); b.location = loc
    return b


def build(cache="lumpia"):
    pl, h = enamel_plate(1.72)
    lf = banana_leaf(3.1, 3.1, 4, lambda x, y: h(x, y) + 0.016, radius=lambda a: 1.48 + 0.05 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 0))))
    wm, fm = wrapper_mat(), filling_mat()
    rolls = []
    base = [(-0.52, 0.05), (-0.26, 0.05), (0.0, 0.05), (0.26, 0.05), (0.52, 0.05), (-0.39, 0.34), (-0.13, 0.34), (0.13, 0.34), (0.39, 0.34), (-0.25, 0.64), (0.02, 0.64), (0.28, 0.64), (-0.08, 0.95), (0.16, 0.95)]
    rng = random.Random(11)
    for i, (y, z) in enumerate(base):
        o = roll(wm, fm, i, rng.uniform(0.92, 1.04))
        o.location = (rng.uniform(-0.12, 0.12) + 0.05, y, 0.25 + z * 1.15)
        o.rotation_euler = (rng.random() * 6.28, rng.uniform(-0.06, 0.06), 1.12 + rng.uniform(-0.28, 0.28))
        # rotate stack so rolls lie diagonally to camera
        p = Matrix.Rotation(1.12, 4, "Z") @ Vector((o.location.x, o.location.y, 0)); o.location.x, o.location.y = p.x, p.y
        rolls.append(o)
    bpy.context.view_layer.update()
    stage("rolls")
    fl = proxy(lf, 900); body(fl, "PASSIVE", "MESH", friction=0.75)
    drop(rolls, 60, cache, 90, mass=0.03, friction=0.7, margin=0.0, bounce=0.1, damp=(0.2, 0.35))
    bpy.data.objects.remove(fl)
    stage("rolls settled")
    d = small_bowl((1.05, 0.98, 0.10)); 
    chili = sauce_mat("sweet_chili", (0.42, 0.040, 0.004), (0.80, 0.17, 0.012), 0.04, 0.006, 0.1, fleck=(0.25, 0.004, 0.001))
    sp = sauce_pool("dipsauce", chili, 0.565, 0.31, None, 60); sp.location = d.location
    return rolls


def setting():
    table("wood_table_001", 0.075, 1.2, bright=0.7, matte=0.72)
    rind, face = citrus_rind(), citrus_face()
    for i, (x, y, z, r) in enumerate([(-1.02, 0.92, 0.30, (0.5, -0.2, 0.3)), (-0.80, 1.16, 0.32, (0.62, 0.25, 1.4))]):
        c = calamansi(rind, face, i); c.location = (x, y, z); c.rotation_euler = r
    for i, (x, y) in enumerate([(-2.05, -0.55), (2.05, -0.20)]):
        c = calamansi(rind, None, i + 5); c.location = (x, y, 0.15); c.rotation_euler = (i, 0.4, 0)
    red = glossy_veg("chili_red", (0.55, 0.012, 0.006), (0.72, 0.035, 0.008)); st = glossy_veg("chili_stem", (0.10, 0.22, 0.02), (0.20, 0.32, 0.05), 0.4)
    for i, (x, y, a) in enumerate([(-1.95, -0.98, 0.5), (-2.15, -0.86, 0.95)]):
        c = chili(red, st, 0.42, 0.040, 0.10, i); c.location = (x, y, 0.045); c.rotation_euler = (0, 0, a)


def light():
    world("warm_restaurant", 0.45, 2.2)
    area((-3.8, 4.2, 4.4), (0, 0, 0.3), 1500, 2.2, (1.0, 0.88, 0.72))
    area((4.5, -1.5, 3.5), (0, 0, 0.4), 420, 4.0, (1.0, 0.93, 0.84))


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    reset(2); build(); setting(); light(); stage("setting")
    camera((0.0, -4.9, 3.5), (0.05, 0.10, 0.28), 62, 7.0, (0, -0.35, 0.5))
    weather()
    use_device(a[1]); quality(int(a[2]), (int(a[3]), int(a[3])))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.splitext(a[0])[0] + ".blend", compress=False)
    render(a[0]); stage("rendered")
