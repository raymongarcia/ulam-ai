"""Ingredients and tableware shared by the dishes in menu.py. 1 unit = 10 cm; colours are linear RGB."""
from kit import *
import adobo as A
import lumpia as L
import sinigang as S
from shrimp import shrimp


# ---------------------------------------------------------------- materials
def food(name, stops, scale=4.0, rough=0.35, bump=(13, 0.010), sss=0.2, r=(1, 0.5, 0.25), s=0.05, coat=0.4, cr=0.1,
         sauce=None, samt=0.6, stretch=None):
    """General food surface: blotchy colour from stops, varied per piece, optionally smeared with sauce."""
    M = Mat(name); rnd = M.n("ObjectInfo").outputs["Random"]
    o = M.n("VectorMath", {0: M.obj(), 1: M.n("CombineXYZ", {0: M.math("MULTIPLY", rnd, 17.0), 1: M.math("MULTIPLY", rnd, 31.0)})}, operation="ADD").outputs[0]
    n = M.noise(M.scaled(o, stretch) if stretch else o, scale, 5, 0.6, 0.5)
    M.m["saucy"] = 1 if sauce else 0; k = max(1, len(stops) - 1)
    col = M.ramp(n, [(0.30 + 0.42 * i / k, c) for i, c in enumerate(stops)])
    col = M.mix(1.0, col, M.n("MapRange", {"Value": rnd, "To Min": 0.84, "To Max": 1.08}), "MULTIPLY")
    if sauce:
        col = M.mix(M.math("MULTIPLY", M.ramp(M.noise(o, 2.6, 4), [(0.40, 0.0), (0.62, 1.0)]), samt), col, sauce)
    b = M.bump(M.noise(M.scaled(o, stretch) if stretch else o, bump[0], 4), bump[1], 0.7)
    return M.out(M.principled(base=col, rough=rough, normal=b, sss=sss, sss_r=r, sss_s=s, coat=coat, coat_rough=cr))


def two_tone(name, attr, a, b, lo=0.45, hi=0.55, **k):
    """Blend two colours along a painted attribute."""
    M = Mat(name); o = M.obj(); n = M.noise(o, k.get("scale", 5), 4)
    f = M.n("MapRange", {"Value": M.math("ADD", M.attr(attr).outputs["Fac"], M.math("MULTIPLY", M.math("SUBTRACT", n, 0.5), k.get("wob", 0.2))), "From Min": lo, "From Max": hi})
    col = M.mix(M.math("MULTIPLY", n, 0.5), M.mix(f, a, b), M.mix(f, tuple(x * 0.7 for x in a), tuple(x * 0.7 for x in b)))
    return M.out(M.principled(base=col, rough=k.get("rough", 0.3), normal=M.bump(M.noise(o, 14, 4), k.get("bump", 0.008), 0.6), sss=k.get("sss", 0.3),
                              sss_r=k.get("r", (1, 0.6, 0.3)), sss_s=k.get("s", 0.05), coat=k.get("coat", 0.4), coat_rough=0.1))


BEEF = [(0.060, 0.023, 0.012), (0.135, 0.058, 0.030), (0.24, 0.118, 0.066)]
PORKB = [(0.20, 0.108, 0.056), (0.35, 0.212, 0.118), (0.51, 0.350, 0.215)]
CHICK = [(0.50, 0.29, 0.10), (0.72, 0.53, 0.25), (0.85, 0.72, 0.45)]
POTATO = [(0.62, 0.40, 0.11), (0.74, 0.53, 0.19), (0.82, 0.64, 0.28)]
CARROT = [(0.62, 0.150, 0.008), (0.78, 0.225, 0.012), (0.86, 0.30, 0.025)]
SQUASH = [(0.72, 0.250, 0.012), (0.84, 0.360, 0.022), (0.90, 0.46, 0.05)]
SAYOTE = [(0.46, 0.56, 0.20), (0.62, 0.70, 0.34), (0.72, 0.78, 0.46)]
RED = [(0.44, 0.012, 0.005), (0.62, 0.030, 0.008), (0.70, 0.065, 0.012)]
GREEN = [(0.045, 0.170, 0.012), (0.085, 0.260, 0.022), (0.15, 0.35, 0.04)]
ONION = [(0.62, 0.50, 0.32), (0.78, 0.70, 0.54), (0.87, 0.82, 0.70)]
EGGY = [(0.74, 0.40, 0.035), (0.84, 0.55, 0.075), (0.90, 0.67, 0.16)]
FRIED = [(0.72, 0.38, 0.085), (0.56, 0.215, 0.030), (0.34, 0.095, 0.012), (0.17, 0.040, 0.006)]


# ---------------------------------------------------------------- shapes
def big_mesh(name, V, F, mat):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(V, "f"), [], np.asarray(F, "i")); me.update(); me.shade_smooth(); me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))


def many(n, make, variants=4):
    """n pieces from a few distinct shapes, sharing meshes."""
    protos = [make(i) for i in range(min(n, variants))]
    return protos + [link(protos[i % len(protos)].copy()) for i in range(len(protos), n)]


def cube(mat, w=0.18, d=0.16, h=0.15, power=5.0, rough=0.05):
    def make(i):
        r = random.Random(i * 7 + int(w * 1000)); f = lambda: r.uniform(0.85, 1.12)
        return lump(block("cube", w * f(), d * f(), h * f(), mat, power * 1.6, 28), [(rough * 0.45, 2.2), (rough * 0.30, 6.0), (0.007, 17), (0.004, 34)], i)
    return make


def disc(mat, face=None, R=0.13, t=0.07, seed=0):
    """Knife-cut round: carrot coin, hotdog slice, tomato slice."""
    side = lathe("disc", smooth_profile([(R - 0.010, -t / 2), (R, -t / 2 + 0.010), (R, t / 2 - 0.010), (R - 0.010, t / 2)], 4), mat, 36)
    cap = lambda z, s: lathe("cap", [((R - 0.010) * f, z + s * 0.006 * (1 - f * f)) for f in (np.linspace(1, 0, 8) if s > 0 else np.linspace(0, 1, 8))], face or mat, 36)
    return lump(join([side, cap(t / 2, 1), cap(-t / 2, -1)]), [(0.018, 5)], seed)


def ribbon(mat, L_=0.5, W=0.14, T=0.03, arc=1.2, cross=0.3, wave=0.03, seed=0, nx=26, ny=7, taper=0.0):
    """Bent strip: pepper, onion, sliced beef, cabbage shreds."""
    V, F = [], []
    for i in range(nx):
        u = i / (nx - 1) - 0.5; a = u * arc
        x, z = (L_ / arc * math.sin(a), L_ / arc * (math.cos(a) - 1)) if abs(arc) > 1e-3 else (L_ * u, 0)
        w = W * (1 - taper * (2 * u) ** 2)
        for j in range(ny):
            v = j / (ny - 1) * 2 - 1
            V.append((x, w * v / 2 + 0.25 * wave * noise.noise(Vector((u * 4, 9, seed))), z + cross * W * (1 - v * v) * 0.5 + wave * noise.noise(Vector((u * 5, v * 1.4, seed * 3.3)))))
    for i in range(nx - 1):
        for j in range(ny - 1): a = i * ny + j; F.append((a, a + ny, a + ny + 1, a + 1))
    ob = mesh_obj("ribbon", V, F, mat)
    s = ob.modifiers.new("s", "SOLIDIFY"); s.thickness = T; s.offset = 0
    b = ob.modifiers.new("b", "SUBSURF"); b.levels = b.render_levels = 1
    apply_mods(ob); ob.data.shade_smooth(); return ob


def ring(mat, R=0.26, w=0.035, h=0.05, seed=0):
    """Onion ring."""
    p = [(R - w / 2, -h / 2), (R + w / 2, -h / 2), (R + w * 0.62, 0), (R + w / 2, h / 2), (R - w / 2, h / 2), (R - w * 0.3, 0), (R - w / 2, -h / 2)]
    ob = lathe("ring", p, mat, 56); r = random.Random(seed)
    for v in ob.data.vertices: v.co.z += 0.035 * noise.noise(Vector((v.co.x * 3, v.co.y * 3, seed))); v.co.x *= 1 + 0.12 * math.sin(seed)
    return ob


def stick(mat, L_=0.34, w=0.022, bend=0.03, seed=0, seg=8):
    r = random.Random(seed); b = r.uniform(-bend, bend)
    return tube("stick", bez((-L_ / 2, 0, 0), (-L_ / 5, b, b * 0.5), (L_ / 5, b, -b * 0.5), (L_ / 2, 0, 0), 12), [w * 0.8] + [w] * 10 + [w * 0.8], mat, seg)


def cabbage(mat, seed=0, L_=0.7, W=0.6):
    """Torn piece of cooked cabbage: pale rib on one side, green ruffle on the other."""
    r = random.Random(seed); ob = ribbon(mat, L_, W * 0.8, 0.016, r.uniform(0.5, 1.3), 0.25, 0.16, seed, 30, 16, 0.25)
    paint(ob, "g", lambda c, i: 0.5 + c.y / (W * 0.8)); return ob


def cabbage_mat():
    return two_tone("cabbage", "g", (0.80, 0.82, 0.60), (0.36, 0.54, 0.13), 0.15, 0.95, wob=0.5, scale=4, rough=0.28, sss=0.45, r=(0.8, 1, 0.5), s=0.05, coat=0.5, bump=0.014)


def pechay(seed=0, L_=1.0):
    g = leaf_mat("pechay", (0.030, 0.115, 0.012), (0.090, 0.220, 0.028), 0.36, (0.42, 0.52, 0.22), 11, 0.2, sheen=0.25)
    st = food("pechay_stem", [(0.62, 0.70, 0.42), (0.80, 0.84, 0.62)], sss=0.4, coat=0.5)
    l = leaf("pechay", g, L_ * 0.62, L_ * 0.46, 0.10, 0.07, seed, tip=-0.3, thick=0.006); apply_mods(l); l.data.transform(Matrix.Translation((L_ * 0.28, 0, 0)))
    t = tube("stem", bez((-L_ * 0.5, 0, 0), (-L_ * 0.3, 0.02, 0.03), (-L_ * 0.1, 0, 0.02), (L_ * 0.1, 0, 0.03), 16), [L_ * w for w in np.linspace(0.085, 0.02, 16)], st, 14, squash=0.4)
    return join([l, t])


def fish_mat(kind):
    M = Mat("fish_" + kind); o = M.obj(); u, v = M.attr("u").outputs["Fac"], M.attr("v").outputs["Fac"]; cut = M.attr("cut").outputs["Fac"]
    n = M.noise(o, 5, 6, 0.62, 0.5)
    sc = M.voronoi(M.scaled(o, (1.0, 1.35, 0.6)), 19)
    if kind == "silver":
        col = M.ramp(M.math("ADD", M.math("MULTIPLY", v, 0.5), M.math("ADD", 0.42, M.math("MULTIPLY", n, 0.16))), [(0.30, (0.74, 0.72, 0.66)), (0.55, (0.50, 0.52, 0.50)), (0.74, (0.105, 0.135, 0.130)), (0.95, (0.035, 0.050, 0.050))])
        col = M.mix(cut, col, (0.80, 0.70, 0.56)); b = M.bump(sc, 0.012, 0.6)
        return M.out(M.principled(base=col, rough=0.26, metal=M.math("MULTIPLY", M.math("SUBTRACT", 1.0, cut), 0.35), normal=b, coat=0.7, coat_rough=0.08, sss=0.1, sss_s=0.03))
    col = M.ramp(n, [(0.28, (0.66, 0.35, 0.085)), (0.46, (0.48, 0.190, 0.032)), (0.62, (0.28, 0.085, 0.014)), (0.80, (0.105, 0.028, 0.006))])
    edge = M.ramp(M.math("ABSOLUTE", v), [(0.70, 0.0), (1.0, 0.7)]); col = M.mix(edge, col, (0.10, 0.028, 0.006))
    col = M.mix(M.ramp(u, [(0.17, 0.6), (0.26, 0.0)]), col, (0.13, 0.040, 0.010))
    col = M.mix(cut, col, (0.80, 0.60, 0.34))
    b = M.bump(sc, 0.018, 0.8); b = M.bump(M.noise(o, 30, 5), 0.008, 0.7, b)
    return M.out(M.principled(base=col, rough=0.36, normal=b, coat=0.3, coat_rough=0.18, sss=0.06, sss_s=0.03))


def fish(kind="fried", L_=2.2, H=0.34, T=0.19, seed=0, u0=0.0, u1=1.0, slashes=(0.36, 0.49, 0.62), bend=0.06, tail=True, fins=True):
    """Lies on its side along X, head at -X. u0..u1 keeps part of the body, with cut faces."""
    m = fish_mat(kind); n, seg = 96, 56; V, U, W, C = [], [], [], []
    hs = lambda u: H * interp([0, 0.03, 0.10, 0.28, 0.45, 0.72, 0.90, 1], [0.06, 0.34, 0.70, 1.0, 0.98, 0.62, 0.27, 0.25], u)
    ts = lambda u: T * interp([0, 0.03, 0.12, 0.30, 0.5, 0.75, 0.92, 1], [0.10, 0.45, 0.86, 1.0, 0.92, 0.55, 0.20, 0.12], u)
    for i in range(n):
        u = u0 + (u1 - u0) * i / (n - 1); h, t = hs(u), ts(u)
        for j in range(seg):
            a = 2 * math.pi * j / seg; v = math.sin(a); z = t * math.copysign(abs(math.cos(a)) ** 0.85, math.cos(a))
            y = h * v + bend * math.sin(math.pi * u); c = 0.0
            if z > 0:
                z -= 0.022 * math.exp(-((u - 0.215 - 0.03 * v * v) / 0.008) ** 2) * (abs(v) < 0.8)
                for s in slashes:
                    g = math.exp(-((u - s - 0.045 * v) / 0.0075) ** 2) * (abs(v) < 0.72); z -= 0.045 * g; c = max(c, g)
            V.append((L_ * (u - 0.5), y, z)); U.append(u); W.append(v); C.append(c)
    F = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(n - 1) for j in range(seg)]
    for i0, flip in ((0, True), ((n - 1) * seg, False)):
        base = [V[i0 + j] for j in range(seg)]; c = tuple(sum(p[k] for p in base) / seg for k in range(3)); prev = [i0 + j for j in range(seg)]
        flesh = 1.0 if (u0 > 0.01 if flip else u1 < 0.99) else 0.0
        for f in (0.96, 0.6, 0.3):
            ringi = []
            for p in base: ringi.append(len(V)); V.append(tuple(c[k] + (p[k] - c[k]) * f for k in range(3))); U.append(U[i0]); W.append(0); C.append(flesh)
            for j in range(seg): q = (prev[j], prev[(j + 1) % seg], ringi[(j + 1) % seg], ringi[j]); F.append(q[::-1] if flip is False else q)
            prev = ringi
        k = len(V); V.append(c); U.append(U[i0]); W.append(0); C.append(flesh)
        F += [(prev[j], prev[(j + 1) % seg], k) if flip else (prev[(j + 1) % seg], prev[j], k) for j in range(seg)]
    body_ = mesh_obj("fish", V, F, m)
    for nm, dat in (("u", U), ("v", W), ("cut", C)): body_.data.attributes.new(nm, "FLOAT", "POINT").data.foreach_set("value", dat)
    parts = [body_]

    def sheet(fn, nu=12, nv=9):
        v = [fn(i / (nu - 1), j / (nv - 1) * 2 - 1) for i in range(nu) for j in range(nv)]
        s_ = mesh_obj("fin", v, [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)], m)
        md = s_.modifiers.new("s", "SOLIDIFY"); md.thickness = 0.014; apply_mods(s_); s_.data.shade_smooth()
        for nm, val in (("u", 0.98), ("v", 0.95), ("cut", 0.0)): paint(s_, nm, lambda c, i, val=val: val)
        parts.append(s_)
    if tail and u1 > 0.99:
        sheet(lambda a, b: (L_ * 0.5 - 0.04 + 0.30 * H * 3 * a * (0.42 + 0.58 * abs(b) ** 1.3), (0.24 * H + 0.92 * H * a) * b, 0.018 * math.sin(b * 9) * a))
    if fins and u0 < 0.4 and u1 > 0.6:
        sheet(lambda a, b: (L_ * (-0.10 + 0.20 * a + 0.03 * (b + 1)), hs(0.4 + 0.20 * a) * 0.95 + bend * math.sin(math.pi * (0.4 + 0.2 * a)) + (b + 1) * 0.5 * H * 0.42 * (1 - a) ** 0.7, 0.012 * math.sin(a * 24)))
        sheet(lambda a, b: (L_ * (0.18 + 0.10 * a + 0.02 * (b + 1)), -hs(0.68 + 0.1 * a) * 0.93 + bend * math.sin(math.pi * 0.7) - (b + 1) * 0.5 * H * 0.26 * (1 - a) ** 0.7, 0.01 * math.sin(a * 20)))
        sheet(lambda a, b: (L_ * (-0.265 + 0.11 * a), -0.05 * H + b * (0.03 + 0.10 * a), ts(0.28) * (0.93 + 0.12 * a)), 8, 5)
    if u0 < 0.05:
        for r_, col, dz in ((0.040, (0.72, 0.66, 0.52), 0.0), (0.022, (0.008, 0.006, 0.006), 0.018)):
            E = Mat("eye"); e = pebble("eye", E.out(E.principled(base=col, rough=0.12, coat=1.0)), r_ * H / 0.34, 0, 0, 2, (1, 1, 0.5))
            e.data.transform(Matrix.Translation((L_ * -0.425, hs(0.075) * 0.22 + 0.01, ts(0.075) * 0.93 + dz)))
            for nm in ("u", "v", "cut"): paint(e, nm, lambda c, i: 0.0)
            parts.append(e)
    return lump(join(parts), [(0.014, 4)], seed)


def butterfly_bangus(L_=2.5, W=0.62):
    """Milkfish split along the back and opened flat, flesh side up, fried."""
    M = Mat("daing"); o = M.obj(); u, v = M.attr("u").outputs["Fac"], M.math("ABSOLUTE", M.attr("v").outputs["Fac"]); n = M.noise(o, 4.5, 6, 0.62, 0.6)
    col = M.ramp(n, [(0.28, (0.74, 0.46, 0.155)), (0.48, (0.60, 0.29, 0.065)), (0.64, (0.38, 0.135, 0.022)), (0.80, (0.17, 0.048, 0.009))])
    col = M.mix(M.ramp(v, [(0.80, 0.0), (0.97, 0.9)]), col, (0.085, 0.030, 0.012)); col = M.mix(M.ramp(v, [(0.0, 0.8), (0.06, 0.0)]), col, (0.13, 0.036, 0.010))
    col = M.mix(M.ramp(u, [(0.15, 0.75), (0.22, 0.0)]), col, (0.15, 0.050, 0.014))
    fl = M.math("SINE", M.math("MULTIPLY", M.math("SUBTRACT", M.math("MULTIPLY", u, 30.0), M.math("MULTIPLY", v, 6.0)), math.pi))
    b = M.bump(fl, 0.020, 0.6); b = M.bump(M.noise(o, 17, 6, 0.65), 0.030, 0.8, b)
    m = M.out(M.principled(base=col, rough=0.36, normal=b, coat=0.35, coat_rough=0.16, sss=0.1, sss_r=(1, 0.5, 0.2), sss_s=0.04))
    nx, ny = 120, 61; V, U, Q = [], [], []
    for i in range(nx):
        a = i / (nx - 1); w = W * interp([0, 0.03, 0.10, 0.20, 0.24, 0.40, 0.65, 0.88, 0.94, 1.0], [0.12, 0.42, 0.72, 0.80, 0.88, 1.0, 0.80, 0.26, 0.20, 0.34], a) * (1 + 0.03 * noise.noise(Vector((a * 9, 0, 0))))
        for j in range(ny):
            b_ = j / (ny - 1) * 2 - 1
            z = 0.085 * (1 - abs(b_) ** 6) * (0.35 if a > 0.9 else 1) - 0.05 * math.exp(-(b_ / 0.05) ** 2) + 0.05 * noise.noise(Vector((a * 7, b_ * 2.5, 3))) + 0.07 * abs(b_) ** 3 * math.sin(a * 6 + b_)
            V.append((L_ * (a - 0.5) + 0.04 * abs(b_) * (a > 0.93), w * b_, z)); U.append(a); Q.append(b_)
    ob = mesh_obj("daing", V, [(i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1) for i in range(nx - 1) for j in range(ny - 1)], m)
    for nm, d in (("u", U), ("v", Q)): ob.data.attributes.new(nm, "FLOAT", "POINT").data.foreach_set("value", d)
    s = ob.modifiers.new("s", "SOLIDIFY"); s.thickness = 0.05; return apply_mods(ob)


def noodles(name, mat, R=1.05, H=0.42, n=420, r=0.020, L_=2.6, z0=0.06, seed=1, depth=0.16, weave=0.035, flat=1.0, center=(0, 0), curl=2.4, z_fn=None):
    """Tangled strands random-walking over a mound, woven over and under each other."""
    g = np.random.default_rng(seed); P, K = 64, 7; ds = L_ / P
    rad = R * np.sqrt(g.random(n)) * 0.96; a = g.random(n) * 2 * np.pi; x, y = rad * np.cos(a), rad * np.sin(a)
    th = g.random(n) * 2 * np.pi; k = g.normal(0, curl, n); base = depth * g.random(n) ** 1.2; ph, fr = g.random(n) * 6.28, g.uniform(4, 8, n)
    pts = np.empty((n, P, 3))
    for i in range(P):
        rr = np.hypot(x, y); dome = H * np.clip(1 - (rr / (R * 1.04)) ** 2, 0, 1) ** 0.75
        pts[:, i] = np.stack([x, y, z0 + dome - base * (0.3 + 0.7 * dome / max(H, 1e-3)) + weave * np.sin(ph + fr * i * ds)], 1)
        k += g.normal(0, curl * 0.35, n) - 0.08 * k; th += k * ds
        inward = np.arctan2(-y, -x); dth = (inward - th + np.pi) % (2 * np.pi) - np.pi
        th += np.where(rr > R * 0.86, dth * np.clip((rr / R - 0.86) * 3.2, 0, 0.6), 0); x = x + np.cos(th) * ds; y = y + np.sin(th) * ds
    pts[..., 2] = np.maximum(pts[..., 2], z0 + r * 0.6 + 0.004 * g.random((n, 1)))
    T = np.gradient(pts, axis=1); T /= np.linalg.norm(T, axis=2, keepdims=True); side = np.cross([0, 0, 1.0], T); side /= np.linalg.norm(side, axis=2, keepdims=True) + 1e-9; up = np.cross(T, side)
    ang = 2 * np.pi * np.arange(K) / K; V = pts[:, :, None] + r * (np.cos(ang)[None, None, :, None] * side[:, :, None] + flat * np.sin(ang)[None, None, :, None] * up[:, :, None])
    V[..., 0] += center[0]; V[..., 1] += center[1]
    idx = np.arange(n * P * K).reshape(n, P, K); q = np.stack([idx[:, :-1], np.roll(idx, -1, 2)[:, :-1], np.roll(idx, -1, 2)[:, 1:], idx[:, 1:]], -1).reshape(-1, 4)
    return big_mesh(name, V.reshape(-1, 3), q, mat)


def mound(name, proto, n, R=1.0, H=0.5, z0=0.06, depth=0.22, seed=2, center=(0, 0), tilt=0.7, sc=(0.88, 1.12)):
    """Loose heap of one small thing, instanced over a dome."""
    g = np.random.default_rng(seed); X = []
    for _ in range(n):
        r = R * math.sqrt(g.random()); a = g.random() * 6.283; d = H * max(0, 1 - (r / R) ** 2) ** 0.7
        q = Euler((g.normal(0, tilt), g.normal(0, tilt), g.random() * 6.283)).to_quaternion()
        X.append((Vector((center[0] + r * math.cos(a), center[1] + r * math.sin(a), max(z0 + 0.012, z0 + d - depth * g.random() ** 1.6))), q, g.uniform(*sc)))
    return scatter(name, proto, X)


def core(mat, R, H, z0, center=(0, 0), sink=0.10):
    """Solid heart of a mound, so no gaps show the plate."""
    prof = [(R * f * 0.97, max(0.004, z0 + H * max(0, 1 - f * f) ** 0.72 - sink)) for f in np.linspace(1, 0, 22)]; prof[-1] = (0.0, prof[-1][1])
    ob = lathe("core", prof, mat, 72); ob.location = (*center, 0); return lump(ob, [(0.06, 3), (0.03, 7)], 2)


def sprinkle(name, proto, n, R, tree, seed=1, center=(0, 0), tilt=0.35, sc=(0.8, 1.2), lift=0.004, rmin=0.0):
    """Scatter toppings on whatever surface is below, aligned to it."""
    g = np.random.default_rng(seed); X = []
    for _ in range(n * 3):
        if len(X) >= n: break
        r = rmin + (R - rmin) * math.sqrt(g.random()); a = g.random() * 6.283; h, nr, _, _ = tree.ray_cast(Vector((center[0] + r * math.cos(a), center[1] + r * math.sin(a), 8)), Vector((0, 0, -1)))
        if h is None or nr.z < 0.25: continue
        q = nr.to_track_quat("Z", "Y") @ Euler((g.normal(0, tilt), g.normal(0, tilt), g.random() * 6.283)).to_quaternion()
        X.append((h + nr * lift, q, g.uniform(*sc)))
    return scatter(name, proto, X)


def fried_egg(seed=0, R=0.46):
    M = Mat("eggwhite"); e = M.attr("e").outputs["Fac"]; o = M.obj(); n = M.noise(o, 9, 5)
    col = M.mix(M.ramp(M.math("ADD", e, M.math("MULTIPLY", M.math("SUBTRACT", n, 0.5), 0.3)), [(0.80, 0.0), (0.93, 0.6), (1.0, 1.0)]), (0.90, 0.88, 0.82), (0.42, 0.170, 0.030))
    w = M.out(M.principled(base=col, rough=0.24, normal=M.bump(M.noise(o, 8, 4), 0.02, 0.6), sss=0.5, sss_r=(1, 0.9, 0.75), sss_s=0.05, coat=0.5, coat_rough=0.08))
    y = food("yolk", [(0.86, 0.330, 0.012), (0.92, 0.43, 0.022)], 2, 0.10, (4, 0.004), 0.5, (1, 0.5, 0.05), 0.08, 0.9, 0.04)
    V, F, E = [(0, 0, 0.045)], [], [0.0]; nr, na = 22, 90
    for i in range(1, nr + 1):
        for j in range(na):
            a = 2 * math.pi * j / na; f = i / nr; Re = R * (1 + 0.16 * noise.noise(Vector((math.cos(a) * 1.6, math.sin(a) * 1.6, seed))) + 0.05 * noise.noise(Vector((math.cos(a) * 6, math.sin(a) * 6, seed))))
            V.append((Re * f * math.cos(a), Re * f * math.sin(a), 0.045 * (1 - f ** 5) + 0.030 * noise.noise(Vector((f * 3 * math.cos(a), f * 3 * math.sin(a), seed + 4))) * f + 0.03 * f ** 8)); E.append(f)
    F = [(0, 1 + j, 1 + (j + 1) % na) for j in range(na)] + [(1 + i * na + j, 1 + (i + 1) * na + j, 1 + (i + 1) * na + (j + 1) % na, 1 + i * na + (j + 1) % na) for i in range(nr - 1) for j in range(na)]
    wh = mesh_obj("egg", V, F, w); wh.data.attributes.new("e", "FLOAT", "POINT").data.foreach_set("value", E)
    yo = lathe("yolk", [(0.165 * math.cos(t), 0.035 + 0.115 * math.sin(t)) for t in np.linspace(0, math.pi / 2 - 0.02, 16)] + [(0, 0.15)], y, 48); yo.data.transform(Matrix.Translation((0.03, 0.02, 0))); paint(yo, "e", lambda c, i: 0)
    return join([wh, yo])


def egg_half(seed=0, s=1.0):
    w = food("boiled_white", [(0.88, 0.86, 0.80), (0.92, 0.91, 0.87)], 2, 0.22, (6, 0.003), 0.5, (1, 0.95, 0.85), 0.05, 0.5, 0.08); y = food("boiled_yolk", [(0.80, 0.36, 0.03), (0.88, 0.50, 0.08)], 5, 0.5, (20, 0.012), 0.3, (1, 0.6, 0.1), 0.05, 0.1)
    R = 0.215 * s
    cup = lathe("eh", [(0, -R)] + [(R * math.cos(t), R * math.sin(t)) for t in np.linspace(-math.pi / 2 + 0.06, 0, 20)] + [(R * 0.97, 0.008), (R * 0.66, 0.006)], w, 56)
    yo = lathe("ey", [(R * 0.665 * f, 0.007 + 0.010 * (1 - f * f)) for f in np.linspace(1, 0, 10)], y, 56); ob = join([cup, yo]); ob.scale = (1.3, 1, 1); bpy.context.view_layer.update(); ob.data.transform(ob.matrix_world); ob.matrix_world = Matrix(); return ob


def bean(col, r=0.028, squash=(1.35, 1, 1)):
    return pebble("bean", food("bean", col, 6, 0.4, (18, 0.006), 0.2, coat=0.4), r, 0.10, 1, 2, squash)


def scallion():
    m = food("scallion", [(0.085, 0.27, 0.020), (0.20, 0.42, 0.05), (0.46, 0.62, 0.20)], 3, 0.3, sss=0.35, r=(0.6, 1, 0.3), coat=0.5)
    ob = lathe("scal", [(0.030, 0), (0.036, 0.004), (0.036, 0.030), (0.030, 0.034), (0.026, 0.030), (0.026, 0.004), (0.030, 0)], m, 18); return ob


def garlic_bits():
    return pebble("gbit", food("toasted_garlic", [(0.66, 0.33, 0.06), (0.50, 0.185, 0.022), (0.30, 0.085, 0.010)], 8, 0.4, (30, 0.006), 0.15, coat=0.35), 0.026, 0.45, 3, 2, (1.2, 0.9, 0.6))


def small_leaf(col=((0.030, 0.120, 0.010), (0.075, 0.210, 0.022)), L_=0.13, W=0.075):
    m = leaf_mat("tiny", *col, 0.42, (0.12, 0.26, 0.04), 7, 0.25, sheen=0.2); ob = leaf("tiny", m, L_, W, 0.004, 0.004, 2, tip=0, n=16, m=9, thick=0.003); return apply_mods(ob)


def cheese(shred=True):
    m = food("cheese", [(0.84, 0.44, 0.045), (0.90, 0.56, 0.10)], 4, 0.38, (20, 0.004), 0.45, (1, 0.6, 0.15), 0.05, 0.2)
    return stick(m, 0.17, 0.010, 0.05, 1, 6) if shred else block("cheese", 0.062, 0.062, 0.058, m, 7, 16)


def ground(name="ground", col=None, sauce=None):
    return pebble(name, food(name, col or [(0.13, 0.050, 0.022), (0.24, 0.105, 0.050), (0.36, 0.18, 0.09)], 9, 0.42, (22, 0.02), 0.1, coat=0.4, sauce=sauce), 0.052, 0.75, 4, 3, (1.15, 0.95, 0.8))


def elbow(mat, r=0.045):
    P = [(0.120 * math.cos(a), 0.120 * math.sin(a), 0) for a in np.linspace(0, 2.0, 14)]; ob = tube("elbow", P, [r] * 14, mat, 14, cap=False)
    m = ob.modifiers.new("s", "SOLIDIFY"); m.thickness = 0.014; return apply_mods(ob)


def ampalaya(seed=0):
    """Bitter gourd half-ring with its warty ridge."""
    m = food("ampalaya", [(0.045, 0.140, 0.010), (0.115, 0.245, 0.024), (0.30, 0.41, 0.095)], 3.2, 0.28, (10, 0.02), 0.35, (0.6, 1, 0.3), 0.05, 0.6, 0.07)
    V, F = [], []; na, ns = 60, 14; R0 = 0.215
    for i in range(na):
        a = math.pi * (1.08 * i / (na - 1) - 0.04); rid = 0.026 * abs(math.sin(a * 6.5 + seed)) + 0.010 * math.sin(a * 23)
        for j in range(ns):
            t = 2 * math.pi * j / ns; out = 0.045 + (rid if math.cos(t) > 0 else 0); V.append(((R0 + out * math.cos(t)) * math.cos(a), (R0 + out * math.cos(t)) * math.sin(a), 0.036 * math.sin(t)))
    F = [(i * ns + j, (i + 1) * ns + j, (i + 1) * ns + (j + 1) % ns, i * ns + (j + 1) % ns) for i in range(na - 1) for j in range(ns)] + [tuple(range(ns)), tuple(reversed(range((na - 1) * ns, na * ns)))]
    return lump(mesh_obj("ampalaya", V, F, m), [(0.02, 4)], seed)


def crusted(ob, seed=0):
    """Rough up a piece into craggy fried batter."""
    return lump(ob, [(0.050, 5.5), (0.040, 11), (0.022, 21)], seed + 40)


def crust_mat():
    M = Mat("crust"); o = M.obj(); n = M.noise(o, 5, 7, 0.68, 0.7); v = M.voronoi(o, 24)
    col = M.ramp(n, [(0.26, (0.78, 0.44, 0.105)), (0.45, (0.62, 0.265, 0.040)), (0.60, (0.42, 0.135, 0.016)), (0.80, (0.20, 0.050, 0.007))])
    b = M.bump(v, 0.045, 0.9); b = M.bump(M.noise(o, 34, 6, 0.7), 0.016, 0.9, b)
    return M.out(M.principled(base=col, rough=0.44, normal=b, coat=0.2, coat_rough=0.22, sss=0.05, sss_s=0.03))


def belly_mat():
    """Lechon kawali: blistered crackling over fat and meat that wander and break up, the way belly really runs."""
    M = Mat("belly"); o = M.obj(); rnd = M.n("ObjectInfo").outputs["Random"]; q = M.n("VectorMath", {0: o, 1: M.n("CombineXYZ", {0: M.math("MULTIPLY", rnd, 9.0), 1: M.math("MULTIPLY", rnd, 5.0)})}, operation="ADD").outputs[0]
    z = M.n("SeparateXYZ", {0: o}).outputs[2]; warp = M.math("ADD", M.math("MULTIPLY", M.math("SUBTRACT", M.noise(q, 1.9, 3), 0.5), 0.34), M.math("MULTIPLY", M.math("SUBTRACT", M.noise(q, 9, 5), 0.5), 0.07))
    zz = M.n("MapRange", {"Value": M.math("ADD", z, warp), "From Min": -0.24, "From Max": 0.24}); f = M.noise(M.scaled(q, (0.8, 8, 8)), 4.5, 8, 0.7, 0.6)
    meat = M.ramp(f, [(0.34, (0.115, 0.036, 0.014)), (0.52, (0.27, 0.105, 0.043)), (0.70, (0.46, 0.225, 0.105))]); fat = M.ramp(M.noise(q, 7, 6), [(0.35, (0.60, 0.36, 0.14)), (0.65, (0.82, 0.64, 0.38))])
    col = M.mix(M.ramp(zz, [(0, 0.0), (0.22, 0.0), (0.27, 1.0), (0.36, 0.9), (0.43, 0.0), (0.70, 0.0), (0.76, 1.0), (0.86, 1.0)]), meat, fat); seared = M.ramp(M.noise(q, 4, 6, 0.65), [(0.50, 0.0), (0.74, 0.75)]); col = M.mix(seared, col, (0.30, 0.105, 0.020))
    skin = M.ramp(M.n("MapRange", {"Value": M.math("ADD", z, M.math("MULTIPLY", M.math("SUBTRACT", M.noise(q, 5, 4), 0.5), 0.05)), "From Min": 0.155, "From Max": 0.185}), [(0, 0.0), (1, 1.0)])
    col = M.mix(skin, col, M.ramp(M.noise(q, 7, 6, 0.66), [(0.3, (0.70, 0.34, 0.060)), (0.52, (0.50, 0.175, 0.022)), (0.72, (0.25, 0.065, 0.009))]))
    b = M.bump(M.math("MULTIPLY", M.voronoi(q, 17), skin), 0.085, 1.0); b = M.bump(f, 0.045, 0.9, b)
    return M.out(M.principled(base=col, rough=0.32, normal=b, sss=0.10, sss_r=(1, 0.5, 0.25), sss_s=0.04, coat=0.4, coat_rough=0.16))


def belly(mat, seed=0):
    """Chopped slab of belly with a rough cleaver edge."""
    r = random.Random(seed * 5 + 2); ob = block("belly", r.uniform(0.26, 0.36), r.uniform(0.13, 0.19), r.uniform(0.20, 0.24), mat, 11, 30)
    sh = Matrix.Identity(4); sh[0][1], sh[2][0], sh[0][2] = r.uniform(-0.35, 0.35), r.uniform(-0.12, 0.12), r.uniform(-0.2, 0.2); ob.data.transform(sh)
    return lump(ob, [(0.055, 2.4), (0.032, 5.5, (0.6, 1.6, 1.6)), (0.018, 11, (0.4, 2.2, 2.2)), (0.007, 26)], seed)


# ---------------------------------------------------------------- tableware
CUPS = {"slate": ((0.085, 0.10, 0.12), (0.20, 0.105, 0.045), 0.5), "cream": ((0.66, 0.58, 0.44), (0.20, 0.105, 0.045), 0.8), "white": ((0.80, 0.79, 0.74), (0.015, 0.05, 0.20), 0.0),
        "sage": ((0.22, 0.28, 0.20), (0.16, 0.10, 0.05), 0.5), "ink": ((0.025, 0.027, 0.032), (0.16, 0.09, 0.04), 0.0), "rust": ((0.30, 0.095, 0.035), (0.08, 0.035, 0.018), 0.6)}


def bowl(kind="slate"):
    if kind == "clay":
        prof = smooth_profile([(0, 0.10), (0.55, 0.11), (1.0, 0.26), (1.30, 0.58), (1.36, 0.80), (1.33, 0.93), (1.40, 1.00), (1.47, 0.985), (1.44, 0.92), (1.47, 0.78), (1.40, 0.50), (1.08, 0.16), (0.62, 0.02), (0.5, 0.0), (0, 0.0)], 8)
        return lathe("bowl", prof, S.terracotta(), 160), 0.64
    col, rim, sp = CUPS[kind]; return A.bowl(ceramic("cup_" + kind, col, rim=rim, z=0.72, speck=sp)), 0.46


def glass_bowl():
    M = Mat("glass"); g = M.principled(base=(0.96, 0.98, 0.98), rough=0.02, trans=1.0, ior=1.45); t = M.n("BsdfTransparent", {"Color": (0.93, 0.96, 0.96)})
    m = M.out(M.n("MixShader", {0: M.math("MAXIMUM", M.n("LightPath").outputs["Is Shadow Ray"], 0.55), 1: g, 2: t})); return A.bowl(m), 0.50


def sizzling_plate():
    M = Mat("iron"); o = M.obj(); n = M.noise(o, 5, 6)
    m = M.out(M.principled(base=M.mix(n, (0.012, 0.012, 0.013), (0.035, 0.033, 0.032)), metal=0.6, rough=0.42, normal=M.bump(M.noise(o, 40, 5), 0.006, 0.7), coat=0.3, coat_rough=0.2))
    p = lathe("iron", smooth_profile([(0, 0.13), (1.0, 0.13), (1.18, 0.16), (1.30, 0.26), (1.36, 0.27), (1.35, 0.23), (1.22, 0.10), (1.02, 0.07), (0, 0.07)], 8), m, 128); p.scale = (1.22, 0.92, 1)
    w = lathe("board", smooth_profile([(0, 0.075), (1.42, 0.075), (1.50, 0.05), (1.48, 0.0), (0, 0.0)], 5), tex_material("board", "wood_table_worn", 0.16, 0.0, (1.1, 0.85, 0.6), bump=0.01), 128); w.scale = (1.22, 0.98, 1)
    bpy.context.view_layer.update()
    for q in (p, w): q.data.transform(q.matrix_world); q.matrix_world = Matrix()
    return p


def dip(loc, deep, thin, R=0.56, fleck=None, mat=None):
    b = L.small_bowl(loc, R); k = R / 0.62; b.scale = (1, 1, 1)
    s = sauce_pool("dipsauce", mat or sauce_mat("dip", deep, thin, 0.04, 0.006, 0.1, fleck), R * 0.905, 0.30, None, 50); s.location = loc; return b


# ---------------------------------------------------------------- assembly
def layer(objs, R, z, gap, seed=1, flat=0.6, squeeze=1.0):
    """Lay pieces out on stacked grids, clear of each other, ready to be dropped."""
    rng = random.Random(seed); spots = []
    k = int(R / gap) + 1
    for i in range(-k, k + 1):
        for j in range(-k, k + 1):
            x, y = (i + 0.5 * (j % 2)) * gap, j * gap * 0.87
            if math.hypot(x, y) <= R: spots.append((x, y))
    todo, lvl = list(objs), 0
    while todo:
        rng.shuffle(spots)
        for x, y in spots:
            if not todo: break
            o = todo.pop(0); o.location = (x * squeeze + rng.uniform(-.04, .04), y * squeeze + rng.uniform(-.04, .04), z + lvl * gap * 0.95 + rng.uniform(0, 0.05)); o.rotation_euler = (rng.uniform(-flat, flat), rng.uniform(-flat, flat), rng.random() * 6.283)
            if "pose" in o: x, y, dz, a, b, c = o["pose"]; o.location = (x, y, z + dz); o.rotation_euler = (a, b, c)
        lvl += 1
    return objs


def stack(items, R, z, gap, seed=1, flat=0.6):
    """Like layer, for a list of pieces or of (pieces, gap) groups piled in order."""
    if not isinstance(items[0], tuple): items = [(items, gap)]
    out = []
    for k, (objs, g) in enumerate(items):
        layer(objs, R, z, g, seed + k, flat); z = max(o.location.z for o in objs) + g; out += objs
    return out


def shelf(z, R, depth):
    s = lathe("shelf", [(0, z - depth), (R * 0.55, z - depth + 0.01), (R * 0.85, z - depth * 0.55), (R * 0.97, z + 0.06), (R * 1.0, z + 0.6), (R * 1.0, z + 5)], None, 40); s.hide_render = True; return s


class Pot:
    """A bowl of something: food settles on a hidden shelf, then sauce or soup is poured to level z."""

    def __init__(s, kind, z=None):
        s.ob, s.z = glass_bowl() if kind == "glass" else bowl(kind)
        if z: s.z = z
        s.R = bvh([s.ob]).ray_cast(Vector((0, 0, s.z)), Vector((1, 0, 0)))[0].x; s.solid = [s.ob]; s.items = []

    def fill(s, items, key, depth=0.22, gap=0.46, spread=0.8, flat=0.7, faces=70, frames=50, seed=1):
        items = stack(items, s.R * spread, s.z + 0.15, gap, seed, flat); sh = shelf(s.z, s.R, depth); body(sh, "PASSIVE", "MESH", friction=0.8)
        drop(items, frames, key, faces, mass=0.03, friction=0.75, margin=0.0, damp=(0.5, 0.6)); bpy.data.objects.remove(sh); s.items += items; s.solid += items; return s

    def pour(s, mat, soup=False, men=0.030, wob=0.008):
        s.pool = sauce_pool("pool", mat, s.R + 0.002, s.z, s.items or None, 120, men, 0.03, wob)
        if soup: add_depth(s.pool, s.items + [s.ob])
        Pot.last = s
        s.solid.append(s.pool); return s

    def top(s, items, key, gap=0.5, spread=0.7, flat=0.35, frames=45, faces=50, seed=2, lift=0.35):
        """Drop toppings onto the filled bowl."""
        layer(items, s.R * spread, s.z + lift + 0.25, gap, seed, flat); fl = [proxy(o, 260) for o in s.items] + [proxy(s.pool, 600), shelf(s.z, s.R, 0.02)]
        for f in fl: body(f, "PASSIVE", "MESH", friction=0.9)
        drop(items, frames, key, faces, mass=0.005, friction=0.9, margin=0.002, damp=(0.7, 0.8))
        for f in fl: bpy.data.objects.remove(f)
        s.items += items; s.solid += items; return s

    def tree(s): return bvh(s.solid)


class Plate:
    """A plate or platter: food settles straight onto it."""

    def __init__(s, R=1.55, leafy=False, oval=1.0, ob=None, h=None, rim=(0.015, 0.05, 0.20)):
        s.ob, s.h = (ob, h) if ob else enamel_plate(R, rim=rim); s.R = R; s.solid = [s.ob]; s.items = []
        if oval != 1.0:
            s.ob.scale = (oval, 1, 1); bpy.context.view_layer.update(); base = s.h; s.h = lambda x, y: base(x / oval, y)
        if leafy:
            rad = R * 0.86; s.leaf = banana_leaf(2.1 * R * oval, 2.1 * R, 4, lambda x, y: s.h(x, y) + 0.016, radius=lambda a: rad * oval / math.hypot(math.cos(a), oval * math.sin(a)) * (1 + 0.03 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 0))))); s.solid.append(s.leaf)

    def fill(s, items, key, gap=0.5, spread=0.62, flat=0.4, z=0.3, faces=70, frames=50, seed=1, placed=False, **k):
        if not placed: items = stack(items, s.R * spread, z, gap, seed, flat)
        fl = [proxy(o, 900) for o in s.solid]
        for f in fl: body(f, "PASSIVE", "MESH", friction=0.8)
        drop(items, frames, key, faces, **{**dict(mass=0.03, friction=0.75, margin=0.0, damp=(0.4, 0.5)), **k})
        for f in fl: bpy.data.objects.remove(f)
        s.items += items; s.solid += items; return s

    def puddle(s, mat, R=0.9, z=0.085, oval=1.0, seed=3):
        p = sauce_pool("puddle", mat, R, z, s.items or None, 90, 0.022, 0.03, 0.004, shape=lambda a: (1 + 0.10 * noise.noise(Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, seed)))) * oval / math.hypot(math.cos(a), oval * math.sin(a)), seed=seed); s.solid.append(p); return s

    def tree(s): return bvh(s.solid)


# ---------------------------------------------------------------- ingredients built the way they really are
def carrot_mat(sauce=None):
    """Real carrot anatomy along X: paler core with a star-shaped edge, rays through the outer flesh, ringed skin."""
    M = Mat("carrot"); M.m["saucy"] = 1 if sauce else 0; o = M.obj(); s = M.n("SeparateXYZ", {0: o}); y, z = s.outputs[1], s.outputs[2]
    r = M.math("SQRT", M.math("ADD", M.math("POWER", y, 2.0), M.math("POWER", z, 2.0))); ang = M.math("ARCTAN2", z, y)
    rays = M.noise(M.n("CombineXYZ", {0: M.math("MULTIPLY", M.math("COSINE", ang), 6.0), 1: M.math("MULTIPLY", M.math("SINE", ang), 6.0), 2: M.math("MULTIPLY", r, 3.0)}), 2.4, 6, 0.65)
    edge = M.math("ADD", r, M.math("MULTIPLY", M.math("SUBTRACT", rays, 0.5), 0.045)); core = M.ramp(edge, [(0.050, 1.0), (0.060, 0.0)]); ringl = M.ramp(M.math("ABSOLUTE", M.math("SUBTRACT", edge, 0.057)), [(0.0, 0.8), (0.007, 0.0)])
    col = M.mix(rays, (0.60, 0.135, 0.008), (0.84, 0.265, 0.022)); col = M.mix(core, col, M.mix(rays, (0.78, 0.33, 0.045), (0.88, 0.46, 0.09))); col = M.mix(ringl, col, (0.90, 0.50, 0.12))
    skin = M.attr("outer").outputs["Fac"]; lines = M.noise(M.scaled(o, (7, 1.2, 1.2)), 5, 5, 0.6, 0.4); col = M.mix(M.math("MULTIPLY", skin, 0.75), col, M.mix(lines, (0.50, 0.105, 0.006), (0.74, 0.20, 0.014)))
    if sauce: col = M.mix(M.math("MULTIPLY", M.ramp(M.noise(o, 3, 4), [(0.45, 0.0), (0.68, 1.0)]), 0.30), col, sauce)
    b = M.bump(rays, 0.010, 0.7); b = M.bump(lines, 0.010, 0.5, b)
    return M.out(M.principled(base=col, rough=0.34, normal=b, sss=0.25, sss_r=(1, 0.4, 0.08), sss_s=0.06, coat=0.45, coat_rough=0.15))


def carrot_cut(mat, seed=0, R=0.115, L_=0.24):
    """Roll-cut carrot: a short cylinder along X with two slanted ends."""
    rg = random.Random(seed); R *= rg.uniform(0.82, 1.12); n, seg = 26, 48; sl = [rg.uniform(-0.55, 0.55) for _ in range(4)]; V, F, O = [], [], []
    prof = [(0, f) for f in np.linspace(0, 0.97, 9)] + [(t, 1.0) for t in np.linspace(0.02, 0.98, n)] + [(1, f) for f in np.linspace(0.97, 0, 9)]
    for t, f in prof:
        for j in range(seg):
            a = 2 * math.pi * j / seg; y, z = R * f * math.cos(a) * (1 - 0.06 * t), R * f * math.sin(a) * (1 - 0.06 * t)
            V.append((L_ * (t - 0.5) + (1 - t) * (sl[0] * y + sl[1] * z) + t * (sl[2] * y + sl[3] * z), y, z)); O.append(1.0 if f == 1.0 and 0.01 < t < 0.99 else 0.0)
    F = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(len(prof) - 1) for j in range(seg)]
    ob = mesh_obj("carrot", V, F, mat); ob.data.attributes.new("outer", "FLOAT", "POINT").data.foreach_set("value", O)
    return lump(ob, [(0.008, 5), (0.004, 14), (0.002, 36)], seed)


def flesh_mat(name, inside, rind, grainy=0.5, sauce=None, samt=0.30, coat=0.35, sss=0.25, r=(1, 0.6, 0.25)):
    """Vegetable flesh on the cut faces, skin or rind on the curved outside (attribute 'outer')."""
    M = Mat(name); M.m["saucy"] = 1 if sauce else 0; rnd = M.n("ObjectInfo").outputs["Random"]; o = M.n("VectorMath", {0: M.obj(), 1: M.n("CombineXYZ", {0: M.math("MULTIPLY", rnd, 11.0)})}, operation="ADD").outputs[0]
    n = M.math("ADD", M.math("MULTIPLY", M.noise(o, 5, 6, 0.62, 0.5), 0.6), M.math("MULTIPLY", M.noise(o, 34, 7, 0.7), 0.4)); k = len(inside) - 1
    col = M.ramp(n, [(0.36 + 0.28 * i / k, c) for i, c in enumerate(inside)]); fibre = M.noise(M.scaled(o, (1, 5, 5)), 6, 6, 0.65, 0.6)
    col = M.mix(M.math("MULTIPLY", M.ramp(fibre, [(0.45, 0.0), (0.7, 1.0)]), 0.35), col, inside[0])
    if rind: col = M.mix(M.attr("outer").outputs["Fac"], col, M.mix(M.noise(o, 9, 6, 0.65, 0.6), *rind))
    if sauce: col = M.mix(M.math("MULTIPLY", M.ramp(M.noise(o, 3, 5), [(0.44, 0.0), (0.68, 1.0)]), samt), col, sauce)
    b = M.bump(M.noise(o, 40, 8, 0.72), 0.012 * grainy * 2, 0.8); b = M.bump(fibre, 0.010, 0.5, b)
    return M.out(M.principled(base=col, rough=0.40, normal=b, sss=sss, sss_r=r, sss_s=0.06, coat=coat, coat_rough=0.16))



def pepper_flesh(col):
    """Bell pepper wall: taut skin outside, paler watery flesh and white ribs inside."""
    M = Mat("bellpep"); o = M.obj(); side = M.attr("outer").outputs["Fac"]; n = M.noise(o, 6, 6, 0.6, 0.4)
    skin = M.ramp(n, [(0.30, col[0]), (0.52, col[1]), (0.72, col[2])]); pale = tuple(min(0.85, c * 1.05 + 0.035) for c in col[2]); inside = M.mix(M.noise(M.scaled(o, (1.5, 6, 6)), 6, 6, 0.65, 0.7), pale, tuple(min(0.9, c * 1.1 + 0.10) for c in col[2]))
    c = M.mix(side, inside, skin); b = M.bump(M.noise(o, 22, 7, 0.66), 0.008, 0.7)
    return M.out(M.principled(base=c, rough=M.mix(side, (0.48,) * 3, (0.24,) * 3), normal=b, sss=0.30, sss_r=(1, 0.5, 0.2), sss_s=0.05, coat=M.math("MULTIPLY", side, 0.7), coat_rough=0.12))


def pepper_strip(mat, seed=0, L_=0.44):
    """Hand-cut strip of pepper wall, 4 mm thick, curved like the fruit it came from."""
    r = random.Random(seed * 3 + 1); W, T, arc = r.uniform(0.085, 0.14), r.uniform(0.032, 0.046), r.uniform(0.7, 1.7); nx, sec = 40, 28; L_ *= r.uniform(0.75, 1.15); V, F, O = [], [], []
    for i in range(nx):
        u = i / (nx - 1) - 0.5; a = u * arc; w = W * (1 + 0.16 * noise.noise(Vector((u * 5, seed, 0)))) * (1 - 0.35 * abs(2 * u) ** 6); t = T * (1 + 0.18 * noise.noise(Vector((u * 6, 5, seed)))) * (1 - 0.3 * abs(2 * u) ** 8)
        x, z = L_ / arc * math.sin(a), L_ / arc * (math.cos(a) - 1); tw = 0.5 * noise.noise(Vector((u * 1.6, 9, seed)))
        for j in range(sec):
            b = 2 * math.pi * j / sec; cy, cz = math.copysign(abs(math.cos(b)) ** 0.35, math.cos(b)), math.copysign(abs(math.sin(b)) ** 0.45, math.sin(b)); y, h = w / 2 * cy, t / 2 * cz + 0.018 * (1 - cy * cy)
            V.append((x + math.sin(a) * h, y * math.cos(tw) - h * math.sin(tw), z + math.cos(a) * (h * math.cos(tw) + y * math.sin(tw)))); O.append(1.0 if cz > 0.75 else 0.0)
    F = [(i * sec + j, i * sec + (j + 1) % sec, (i + 1) * sec + (j + 1) % sec, (i + 1) * sec + j) for i in range(nx - 1) for j in range(sec)] + [tuple(reversed(range(sec))), tuple(range((nx - 1) * sec, nx * sec))]
    ob = mesh_obj("pepper", V, F, mat); ob.data.attributes.new("outer", "FLOAT", "POINT").data.foreach_set("value", O); return lump(ob, [(0.010, 5), (0.004, 14)], seed)


def bits(pot, n=70, seed=11, green=True):
    """What is always floating in a real sauce: minced garlic and onion, cracked pepper, a little green."""
    t = pot.tree(); mk = lambda nm, c, r, sq: pebble(nm, food(nm, c, 9, 0.45, (30, 0.006), 0.1, coat=0.2), r, 0.5, 3, 2, sq)
    sprinkle("mince", mk("mince", [(0.52, 0.34, 0.12), (0.72, 0.54, 0.26)], 0.017, (1.3, 0.9, 0.5)), n, pot.R * 0.97, t, seed, lift=0.002)
    sprinkle("crack", mk("crack", [(0.010, 0.006, 0.004), (0.045, 0.028, 0.018)], 0.0085, (1.2, 0.9, 0.7)), int(n * 1.3), pot.R * 0.97, t, seed + 1, lift=0.002)
    if green: sprinkle("herb", mk("herb", [(0.030, 0.085, 0.010), (0.080, 0.17, 0.025)], 0.014, (1.7, 0.8, 0.2)), int(n * 0.6), pot.R * 0.95, t, seed + 2, lift=0.003)
