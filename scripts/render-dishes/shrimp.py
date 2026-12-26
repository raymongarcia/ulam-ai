"""A cooked shrimp with real anatomy: carapace and toothed rostrum, stalked eyes, overlapping tail plates, legs and fan."""
from kit import *


def shell_mat():
    M = Mat("shrimp"); u, d, e = (M.attr(x).outputs["Fac"] for x in ("u", "d", "plate")); o = M.obj()
    n = M.noise(o, 5, 6, 0.62, 0.6); speck = M.ramp(M.noise(o, 46, 5, 0.7), [(0.54, 0.0), (0.68, 1.0)])
    back = M.n("MapRange", {"Value": M.math("ADD", d, M.math("MULTIPLY", M.math("SUBTRACT", n, 0.5), 1.0)), "From Min": -0.75, "From Max": 0.85}).outputs[0]
    col = M.mix(back, (0.86, 0.60, 0.42), (0.74, 0.185, 0.040)); col = M.mix(M.math("MULTIPLY", speck, 0.45), col, (0.56, 0.075, 0.016))
    head = M.ramp(u, [(0.30, 1.0), (0.40, 0.0)]); col = M.mix(M.math("MULTIPLY", head, 0.75), col, M.mix(M.ramp(M.noise(o, 11, 6, 0.66, 0.8), [(0.40, 0.0), (0.62, 1.0)]), M.mix(back, (0.78, 0.46, 0.20), (0.62, 0.115, 0.022)), M.mix(back, (0.66, 0.25, 0.060), (0.34, 0.036, 0.010))))
    col = M.mix(M.math("MULTIPLY", e, 0.6), col, (0.60, 0.085, 0.016)); col = M.mix(M.ramp(u, [(0.90, 0.0), (0.97, 1.0)]), col, (0.56, 0.055, 0.010))
    b = M.bump(e, 0.012, 0.6); b = M.bump(n, 0.010, 0.5, b)
    return M.out(M.principled(base=col, rough=0.33, normal=b, sss=M.ramp(u, [(0.88, 0.35), (0.95, 0.03)]), sss_r=(1, 0.38, 0.2), sss_s=0.06, coat=0.5, coat_rough=0.2))


def tagged(ob, u=0.2, d=0.6, plate=0.0):
    for nm, v in (("u", u), ("d", d), ("plate", plate)):
        if nm not in ob.data.attributes: paint(ob, nm, lambda c, i, v=v: v)
    return ob


def shrimp(seed=0, s=1.0, head=False):
    """Lies on its side, curled in the XY plane, about 11 cm with the head on."""
    r = random.Random(seed * 17 + 3); m = shell_mat(); T0 = 0.0 if head else 0.375; N, S = 190, 44
    curl = r.uniform(2.7, 3.3); pts, nrm = [], []; p = Vector((0, 0, 0)); a = r.uniform(-0.1, 0.1); L_ = 1.12
    for i in range(N):
        t = i / (N - 1); a += (0.25 if t < 0.34 else curl / 0.66) * (1 / (N - 1)) * (1.0 if t < 0.34 else 1.25 - 0.5 * (t - 0.34) / 0.66)
        d = Vector((math.cos(a), math.sin(a), 0)); p = p + d * L_ / (N - 1); pts.append(p.copy()); nrm.append(Vector((d.y, -d.x, 0)))
    V, F, U, D, E = [], [], [], [], []; rows = [i for i in range(N) if i / (N - 1) >= T0]
    for i in rows:
        t = i / (N - 1); h = interp([0, 0.03, 0.08, 0.17, 0.28, 0.36, 0.45, 0.65, 0.82, 0.92, 1.0], [0.018, 0.040, 0.072, 0.104, 0.118, 0.116, 0.108, 0.092, 0.066, 0.040, 0.010], t); w = h * interp([0, 0.2, 0.4, 0.9, 1], [0.75, 0.80, 0.84, 0.80, 1.3], t); e = 0.0
        if t > 0.365:
            q = (t - 0.365) / 0.575 * 6; f = q % 1 if q < 6 else 0.5; h *= 1 + 0.085 * f ** 2.2 - 0.03; w *= 1 + 0.075 * f ** 2.2 - 0.03; e = max(0.0, (f - 0.86) / 0.14) if q < 6 else 0
        if abs(t - 0.352) < 0.012: h *= 1.03; e = 0.7
        gv = [math.exp(-((t - 0.175 - 0.055 * math.cos(2 * math.pi * j / S)) / 0.0085) ** 2) * (t < 0.34) for j in range(S)]
        for j in range(S):
            b = 2 * math.pi * j / S; dv = math.cos(b); hh = h * (1 - 0.050 * gv[j]) * (1 + (0.022 * noise.noise(Vector((t * 38, b * 3.2, seed))) + 0.014 * noise.noise(Vector((t * 90, b * 8, seed)))) * (t < 0.36)) * (1.0 if dv > 0 else 0.92 - 0.10 * (t < 0.36))
            V.append(pts[i] + nrm[i] * (hh * math.copysign(abs(dv) ** 0.92, dv)) + Vector((0, 0, w * math.copysign(abs(math.sin(b)) ** 0.9, math.sin(b))))); U.append(t); D.append(dv); E.append(max(e, 0.55 * gv[j]))
    n = len(rows); F = [(i * S + j, i * S + (j + 1) % S, (i + 1) * S + (j + 1) % S, (i + 1) * S + j) for i in range(n - 1) for j in range(S)] + [tuple(range(S)), tuple(reversed(range((n - 1) * S, n * S)))]
    body_ = mesh_obj("shrimp", V, F, m)
    for nm, dat in (("u", U), ("d", D), ("plate", E)): body_.data.attributes.new(nm, "FLOAT", "POINT").data.foreach_set("value", dat)
    parts = [lump(body_, [(0.010, 6), (0.004, 16)], seed)]
    at = lambda t: (pts[int(t * (N - 1))], nrm[int(t * (N - 1))], (pts[min(N - 1, int(t * (N - 1)) + 2)] - pts[max(0, int(t * (N - 1)) - 2)]).normalized()); Z = Vector((0, 0, 1))
    # tail fan: four blades and a pointed telson
    c, nn, tt = at(0.985)
    for k, ln in ((-0.62, 0.15), (-0.28, 0.18), (0.28, 0.18), (0.62, 0.15), (0.0, 0.13)):
        side = Z * math.sin(k) + tt * math.cos(k); f = leaf("fan", m, ln, 0.030 if k == 0 else 0.062, 0.006, 0.004, seed + k, tip=-0.5 if k else 0.8, n=14, m=7, thick=0.005); apply_mods(f)
        R = Matrix((side, side.cross(nn).normalized(), nn)).transposed().to_4x4(); f.data.transform(Matrix.Translation(c + side * ln * 0.45) @ R); parts.append(tagged(f, 1.0, 0.7))
    # swimmerets under the tail
    for q in range(5):
        c, nn, tt = at(0.43 + 0.085 * q)
        for sg in (-1, 1):
            f = leaf("swim", m, 0.105 - 0.008 * q, 0.030, 0.01, 0.006, q, tip=0.2, n=9, m=5, thick=0.004); apply_mods(f); dr = (-nn * 0.9 + tt * 0.55 + Z * 0.25 * sg).normalized(); R = Matrix((dr, dr.cross(Z).normalized(), Z)).transposed().to_4x4()
            f.data.transform(Matrix.Translation(c - nn * 0.075 + Z * 0.040 * sg + dr * 0.040) @ R); parts.append(tagged(f, 0.6, -0.1))
    if head:
        c, nn, tt = at(0.05); ros = [c + nn * 0.045 + tt * 0.10, c + nn * 0.058 + tt * 0.0, c + nn * 0.062 - tt * 0.10, c + nn * 0.080 - tt * 0.24]; P = bez(*ros, 22); parts.append(tagged(tube("rostrum", P, [0.017 * (1 - i / 22) + 0.0016 for i in range(22)], m, 12, squash=0.55), 0.05, 1.0))
        for q in range(6):  # teeth along the rostrum
            b0 = P[4 + q * 2]; parts.append(tagged(tube("tooth", [b0, b0 + nn * 0.012 - tt * 0.006, b0 + nn * 0.021 - tt * 0.016], [0.0052, 0.0034, 0.0006], m, 8), 0.05, 1.0))
        Ey = Mat("eye"); em = Ey.out(Ey.principled(base=(0.010, 0.007, 0.006), rough=0.42, spec=0.35)); c, nn, tt = at(0.075)
        for sg in (-1, 1):
            b0 = c + nn * 0.024 + Z * 0.040 * sg; tip = b0 - tt * 0.030 + Z * 0.026 * sg; parts.append(tagged(tube("stalk", [b0, (b0 + tip) / 2, tip], [0.0095, 0.0070, 0.0085], m, 10), 0.1, 0.9)); y = pebble("eye", em, 0.0135, 0.0, 0, 3, (1.0, 1.0, 0.85)); y.data.transform(Matrix.Translation(tip)); parts.append(tagged(y, 0.0, 0.0))
        for q in range(5):  # walking legs, folded back
            c, nn, tt = at(0.13 + 0.045 * q)
            for sg in (-1, 1):
                b0 = c - nn * 0.078 + Z * 0.028 * sg; k = r.uniform(0.75, 1.15); knee = b0 - nn * 0.055 * k - tt * r.uniform(0.01, 0.05) + Z * 0.030 * sg; ankle = knee - nn * r.uniform(0.005, 0.035) + tt * 0.115 * k + Z * r.uniform(-0.01, 0.02) * sg; tip = ankle + tt * 0.075 * k - nn * r.uniform(-0.02, 0.03)
                P = [b0.lerp(knee, x) for x in (0, 0.5, 0.95)] + [knee.lerp(ankle, x) for x in (0.05, 0.35, 0.7, 0.96)] + [ankle.lerp(tip, x) for x in (0.06, 0.5, 1.0)]; parts.append(tagged(tube("leg", P, [0.0082, 0.0074, 0.0078, 0.0070, 0.0058, 0.0050, 0.0054, 0.0044, 0.0030, 0.0010], m, 8), 0.2, 0.2))
        c, nn, tt = at(0.02)
        for sg in (-1, 1):  # long feelers sweep back over the body, short ones point ahead
            b0 = c + Z * 0.016 * sg; P = bez(b0, b0 - tt * 0.26 + nn * 0.10 + Z * 0.05 * sg, b0 - tt * 0.10 + nn * 0.42 + Z * 0.10 * sg, b0 + tt * 0.50 + nn * (0.40 + 0.1 * sg) + Z * 0.05, 40); parts.append(tagged(tube("feeler", P, [0.0055 * (1 - 0.72 * i / 39) for i in range(40)], m, 7), 0.97, 0.8))
            P = bez(b0, b0 - tt * 0.08 + nn * 0.02, b0 - tt * 0.15 + nn * 0.02 * sg, b0 - tt * 0.24 - nn * 0.03 * sg, 12); parts.append(tagged(tube("short", P, [0.0045 * (1 - 0.7 * i / 11) for i in range(12)], m, 6), 0.97, 0.6))
    ob = join(parts); mid = pts[int(0.55 * (N - 1))]; ctr = sum((v.co for v in body_.data.vertices), Vector()) / max(1, len(body_.data.vertices)) if False else sum((pts[i] for i in rows), Vector()) / len(rows)
    ob.data.transform(Matrix.Scale(s, 4) @ Matrix.Translation(-ctr)); return ob
