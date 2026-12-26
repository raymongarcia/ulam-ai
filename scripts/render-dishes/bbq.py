"""Pork Barbecue: glazed skewers on a street grill over live coals, at dusk."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *


def glaze_mat():
    M = Mat("bbq"); o = M.obj()
    n = M.noise(o, 3.4, 6, 0.62, 0.8)
    col = M.ramp(n, [(0.28, (0.085, 0.012, 0.003)), (0.44, (0.23, 0.036, 0.006)), (0.58, (0.42, 0.082, 0.011)), (0.76, (0.62, 0.190, 0.026))])
    edge = M.attr("edge").outputs["Fac"]
    ch = M.math("ADD", M.math("MULTIPLY", edge, 0.55), M.math("MULTIPLY", M.noise(o, 7, 6, 0.65), 0.85))
    char = M.ramp(ch, [(0.60, 0.0), (0.80, 1.0)])
    col = M.mix(char, col, (0.010, 0.005, 0.003))
    fib = M.noise(M.scaled(o, (6, 1.4, 6)), 5, 5, 0.62, 0.5)
    b = M.bump(fib, 0.030, 0.8); b = M.bump(M.noise(o, 24, 5), 0.010, 0.7, b)
    cn = M.bump(M.noise(o, 8, 4), 0.02, 0.6)
    ro = M.mix(char, (0.30,) * 3, (0.62,) * 3)
    return M.out(M.principled(base=col, rough=ro, normal=b, sss=0.06, sss_r=(1, 0.3, 0.1), sss_s=0.04, coat=M.math("SUBTRACT", 0.95, M.math("MULTIPLY", char, 0.7)), coat_rough=0.08, coat_normal=cn))


def bamboo():
    M = Mat("stick"); o = M.obj()
    n = M.noise(M.scaled(o, (0.6, 14, 14)), 4, 4)
    x = M.n("SeparateXYZ", {0: o}).outputs[0]
    burn = M.n("MapRange", {"Value": M.math("ADD", x, M.math("MULTIPLY", n, 0.2)), "From Min": 1.36, "From Max": 1.62})
    col = M.mix(burn, M.mix(n, (0.44, 0.27, 0.11), (0.66, 0.46, 0.22)), (0.02, 0.012, 0.008))
    return M.out(M.principled(base=col, rough=0.5, normal=M.bump(n, 0.006, 0.6)))


def skewer(gm, bm, seed=0, pieces=7):
    """Stick lies along X; meat from x=0.12 to 1.5. 28 cm."""
    r = random.Random(seed)
    parts = [tube("stick", [(x, 0, 0.004 * math.sin(x * 3 + seed)) for x in np.linspace(-1.15, 1.66, 30)], [0.020] * 27 + [0.016, 0.010, 0.002], bm, 12)]
    x = 0.16
    for i in range(pieces):
        w, t, l = r.uniform(0.21, 0.29), r.uniform(0.080, 0.105), r.uniform(0.125, 0.155)
        yaw = r.uniform(-0.35, 0.35)
        dy = r.uniform(-0.05, 0.05)
        ob = blob("meat", [((0, dy, 0), (l, w, t), (r.uniform(-.3, .3), r.uniform(-.35, .35), yaw)),
                           ((r.uniform(-.03, .03), dy + 0.10, 0.02), (l * 0.95, w * 0.62, t * 1.05), (r.uniform(-.5, .5), 0.2, yaw + 0.3)),
                           ((r.uniform(-.03, .03), dy - 0.11, -0.01), (l * 0.9, w * 0.58, t * 0.95), (r.uniform(-.5, .5), -0.2, yaw - 0.3))], gm, 0.015, 4)
        lump(ob, [(0.060, 2.6), (0.030, 6.0), (0.020, 13), (0.008, 30)], seed * 11 + i)
        paint(ob, "edge", lambda c, k, w=w, t=t: min(1.0, abs(c.y) / (w * 1.15)) ** 2.0 + max(0.0, -c.z / t) * 0.55)
        ob.data.transform(Matrix.Translation((x, 0, 0)))
        x += l * 1.22
        parts.append(ob)
    ob = join(parts[1:] + parts[:1])
    return ob


def coal_mats():
    """Lump charcoal: glowing hot in the crevices, grey ash on the exposed faces."""
    M = Mat("coal"); o = M.obj(); p = M.pos()
    n = M.noise(o, 3.5, 7, 0.68, 0.5)
    wn = M.n("TexNoise", {"Vector": p, "Scale": 0.9, "Detail": 3.0}, noise_dimensions="4D"); wn.name = "breath"; w = wn.outputs[0]
    up = M.n("SeparateXYZ", {0: M.n("NewGeometry").outputs["Normal"]}).outputs[2]
    heat = M.math("ADD", M.math("SUBTRACT", M.math("ADD", n, M.math("MULTIPLY", w, 0.75)), M.math("MULTIPLY", up, 0.16)), M.attr("flick").outputs["Fac"])
    M.heat = heat
    heat = M.math("MULTIPLY", heat, 0.8)
    e = M.ramp(heat, [(0.69, (0, 0, 0)), (0.76, (0.50, 0.040, 0.0)), (0.84, (0.90, 0.20, 0.006)), (0.95, (1.0, 0.46, 0.06))])
    ash = M.ramp(M.math("ADD", M.math("MULTIPLY", up, 0.35), M.noise(o, 8, 6, 0.7)), [(0.52, (0.012, 0.011, 0.010)), (0.74, (0.17, 0.16, 0.15)), (0.95, (0.42, 0.40, 0.38))])
    b = M.bump(M.noise(o, 6, 8, 0.7), 0.07, 0.9)
    return M.out(M.principled(base=ash, rough=0.95, normal=b, spec=0.2, emit=e, emit_s=1.25))


def metal(name="grate", rust=0.5):
    M = Mat(name); o = M.pos()
    n = M.noise(o, 4, 7, 0.65)
    col = M.mix(M.ramp(n, [(0.45, 0.0), (0.7, rust)]), (0.055, 0.052, 0.050), (0.09, 0.032, 0.013))
    return M.out(M.principled(base=col, metal=0.85, rough=M.ramp(n, [(0.3, 0.28), (0.7, 0.62)]), normal=M.bump(M.noise(o, 26, 5), 0.008, 0.6), coat=0.3, coat_rough=0.25))


GRATE_Z = 1.05


def build(n=6):
    cm = coal_mats(); rng = random.Random(3)
    protos = []
    for i in range(5):
        b = blob("coal", [((rng.uniform(-.08, .08), rng.uniform(-.08, .08), 0), (rng.uniform(.17, .27), rng.uniform(.12, .19), rng.uniform(.10, .16)), (rng.random(), rng.random(), 0)) for _ in range(3)], cm, 0.028, 1)
        lump(b, [(0.16, 3.5), (0.07, 8)], i); protos.append(b)
    X = {i: [] for i in range(5)}
    for layer in range(2):
        for gx in np.arange(-3.4, 3.5, 0.33):
            for gy in np.arange(-1.7, 2.3, 0.30):
                X[rng.randrange(5)].append((Vector((gx + rng.uniform(-.12, .12), gy + rng.uniform(-.12, .12), 0.12 + layer * 0.19 + rng.uniform(-.05, .07))),
                                            Euler([rng.random() * 6.28 for _ in range(3)]).to_quaternion(), rng.uniform(0.8, 1.2)))
    for i in range(5): scatter(f"coals{i}", protos[i], X[i])
    gm = metal()
    bars = []
    for i, x in enumerate(np.arange(-3.6, 3.7, 0.27)):
        bars.append(tube("bar", [(x, -2.2, GRATE_Z), (x, 0, GRATE_Z - 0.012), (x, 2.6, GRATE_Z)], [0.026] * 3, gm, 14))
    for y in (-1.95, 2.35): bars.append(tube("bar", [(-3.8, y, GRATE_Z - 0.05), (3.8, y, GRATE_Z - 0.05)], [0.036] * 2, gm, 14))
    tray = metal("tray", 0.9)
    for y, t in ((-2.35, 0), (2.75, 0)):
        mesh_obj("wall", [(-5, y, -0.4), (5, y, -0.4), (5, y, 0.93), (-5, y, 0.93), (-5, y - 0.05, -0.4), (5, y - 0.05, -0.4), (5, y - 0.05, 0.93), (-5, y - 0.05, 0.93)],
                 [(0, 1, 2, 3), (5, 4, 7, 6), (3, 2, 6, 7)], tray, False)
    mesh_obj("floor", [(-6, -2.4, -0.02), (6, -2.4, -0.02), (6, 2.8, -0.02), (-6, 2.8, -0.02)], [(0, 1, 2, 3)], tray, False)
    stage("grill")
    g, bm = glaze_mat(), bamboo(); sk = []
    for i in range(n):
        o = skewer(g, bm, i); y = -1.15 + i * 0.56
        o.location = (-0.55 + rng.uniform(-.10, .10), y, GRATE_Z + 0.135); o.rotation_euler = (rng.uniform(-.25, .25), 0, 0.10 + rng.uniform(-.06, .06)); sk.append(o)
    stage("skewers")
    return sk, cm


def light():
    world("warm_restaurant_night", 0.30, 1.0, cam_strength=0.05); bokeh_lights(20, (30, 44), (-14, 9), (-13, -3), 15)
    area((-3.2, 5.2, 4.6), (0, 0, 1.0), 620, 2.2, (1.0, 0.76, 0.50))
    area((4.0, -3.5, 4.4), (0, 0, 1.0), 170, 3.0, (0.72, 0.82, 1.0))
    area((0, 0.1, 0.62), (0, 0.1, 3), 60, 5.0, (1.0, 0.22, 0.03), 3.0)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    reset(4); build(); light(); stage("setting")
    camera((1.9, -4.6, 3.55), (0.22, -0.05, 1.08), 66, 5.6, (0.35, -0.55, 1.22))
    weather()
    use_device(a[1]); quality(int(a[2]), (int(a[3]), int(a[3])))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.splitext(a[0])[0] + ".blend", compress=False)
    render(a[0]); stage("rendered")
