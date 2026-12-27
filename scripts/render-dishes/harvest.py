"""Cut pieces of food out of levelled scans and keep them in a small library.
args: scan_dir lib_dir name...   (no names: everything that is missing)

A piece is an outline drawn on the scan's numbered grid (see level.py). The surface inside it is kept, the plate it lay on
is dropped by colour or height, and the open underside is closed with a skirt, so it can fall, float and be stacked."""
import json, math, os, sys, time, traceback
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pieces import PIECES


def inside(P, poly):
    """Which points lie in the outline."""
    x, y = P[:, 0], P[:, 1]; r = np.zeros(len(P), bool); q = np.array(poly, float); j = len(q) - 1
    for i in range(len(q)):
        (xi, yi), (xj, yj) = q[i], q[j]
        with np.errstate(divide="ignore", invalid="ignore"): r ^= ((yi > y) != (yj > y)) & (x < (xj - xi) * (y - yi) / (yj - yi) + xi)
        j = i
    return r


def ellipse(x, y, a, b=None, rot=0, n=40):
    b = b or a; c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return [(x + a * math.cos(t) * c - b * math.sin(t) * s, y + a * math.cos(t) * s + b * math.sin(t) * c) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def picture(m):
    """The colour photo a scan material shows."""
    if not m or not m.use_nodes: return None
    b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    for name in ("Base Color", "Emission Color"):
        if b and b.inputs[name].links:
            stack = [b.inputs[name].links[0].from_node]
            while stack:
                n = stack.pop()
                if n.type == "TEX_IMAGE": return n.image
                stack += [l.from_node for i in n.inputs for l in i.links]
    return next((n.image for n in m.node_tree.nodes if n.type == "TEX_IMAGE"), None)


def biggest(F, nv, keep=1, least=0.05):
    """The largest connected patches of faces."""
    lab = np.arange(nv)
    while True:
        lo = lab[F].min(1); new = lab.copy(); np.minimum.at(new, F.ravel(), np.repeat(lo, F.shape[1])); new = new[new]
        if (new == lab).all(): break
        lab = new
    l = lab[F[:, 0]]; u, c = np.unique(l, return_counts=True); o = np.argsort(-c)[:keep]; o = [i for i in o if c[i] > least * c.max()]
    return np.isin(l, u[o])


def cut(o, spec):
    me = o.data; me.calc_loop_triangles(); nt = len(me.loop_triangles)
    F = np.empty(nt * 3, "i"); me.loop_triangles.foreach_get("vertices", F); F = F.reshape(-1, 3)
    L = np.empty(nt * 3, "i"); me.loop_triangles.foreach_get("loops", L); L = L.reshape(-1, 3)
    mi = np.empty(nt, "i"); me.loop_triangles.foreach_get("material_index", mi)
    V = np.empty(len(me.vertices) * 3, "f"); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3)
    uv = np.empty(len(me.loops) * 2, "f"); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
    if spec.get("turn"):  # a side of the scan, brought to the top first
        from mathutils import Euler
        R = np.array(Euler([math.radians(v) for v in spec["turn"]]).to_matrix()); V = V @ R.T
        c = (np.percentile(V, 1, 0) + np.percentile(V, 99, 0)) / 2; V = V - c
    paint = None
    if me.color_attributes and not any(picture(m) for m in me.materials):
        ca = me.color_attributes[0]; paint = np.empty(len(ca.data) * 4, "f"); ca.data.foreach_get("color", paint); paint = paint.reshape(-1, 4); corner = ca.domain == "CORNER"
    C = V[F].mean(1); out = spec.get("poly"); keep = inside(C, out if isinstance(out, list) else ellipse(*out)) if out else np.ones(nt, bool)
    for hole in spec.get("not", ()): keep &= ~inside(C, hole if isinstance(hole, list) else ellipse(*hole))
    if "z" in spec: keep &= (C[:, 2] > spec["z"][0]) & (C[:, 2] < spec["z"][1])
    if "plane" in spec:  # height above the plate, whose level is measured where it is bare
        pts = np.array(spec["plane"][0], float); hs = []
        for x, y in pts: d = (C[:, 0] - x) ** 2 + (C[:, 1] - y) ** 2; hs.append(np.median(C[np.argsort(d)[:60], 2]))
        A = np.c_[pts, np.ones(len(pts))]; k, *_ = np.linalg.lstsq(A, np.array(hs), rcond=None); keep &= C[:, 2] > C[:, 0] * k[0] + C[:, 1] * k[1] + k[2] + spec["plane"][1]
    if "drop" in spec:  # plate by colour: paler and greyer than the food
        lum, sat = spec["drop"]; rgb = np.ones((nt, 3), "f"); cu = uv[L].mean(1)
        for i, m in enumerate(me.materials):
            im = picture(m); sel = mi == i
            if not im or not sel.any(): continue
            w, h = im.size; px = np.empty(w * h * 4, "f"); im.pixels.foreach_get(px); px = px.reshape(h, w, 4)
            rgb[sel] = px[np.clip((cu[sel, 1] % 1 * h).astype(int), 0, h - 1), np.clip((cu[sel, 0] % 1 * w).astype(int), 0, w - 1), :3]
        mx, mn = rgb.max(1), rgb.min(1); keep &= ~((rgb.mean(1) > lum) & ((mx - mn) / np.maximum(mx, 1e-3) < sat))
    F, L, mi = F[keep], L[keep], mi[keep]; G = L if paint is not None and corner else F
    # scans split vertices along texture seams: weld them so the piece is one surface
    q = np.round(V / 1e-4).astype(np.int64); _, first, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); W = V[first]; F = inv[F]
    ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); F, L, mi, G = F[ok], L[ok], mi[ok], G[ok]
    g = biggest(F, len(W), spec.get("parts", 1), spec.get("least", 0.05)); F, L, mi, G = F[g], L[g], mi[g], G[g]
    used, F2 = np.unique(F, return_inverse=True); F2 = F2.reshape(-1, 3); W = W[used]
    n = bpy.data.meshes.new(spec["name"]); n.vertices.add(len(W)); n.vertices.foreach_set("co", W.ravel()); n.loops.add(len(F2) * 3); n.loops.foreach_set("vertex_index", F2.ravel().astype("i")); n.polygons.add(len(F2)); n.polygons.foreach_set("loop_start", np.arange(0, len(F2) * 3, 3, dtype="i")); n.polygons.foreach_set("material_index", mi)
    u = n.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", uv[L].ravel()); ims = [picture(m) for m in me.materials]
    if paint is not None: n.color_attributes.new("paint", "FLOAT_COLOR", "CORNER").data.foreach_set("color", paint[G.ravel()].ravel())
    n.update(calc_edges=True); n.validate()
    return n, ims


def crumbs(bm):
    """Keep only the largest connected part."""
    parts, todo = [], set(bm.faces)
    while todo:
        st, g = [todo.pop()], []
        while st:
            f = st.pop(); g.append(f)
            for e in f.edges:
                for x in e.link_faces:
                    if x in todo: todo.discard(x); st.append(x)
        parts.append(g)
    big = max(parts, key=len); bmesh.ops.delete(bm, geom=[f for g in parts if g is not big for f in g], context="FACES")


def mirror(ob, flat, level=False, at=86, thick=0.55):
    """The unseen half is the seen half turned over, a little flatter. The steep, badly scanned foot is cut away first,
    so both halves meet along one clean seam."""
    V = grab(ob); rim = rim_of(ob); wide = min(V[:, 0].max() - V[:, 0].min(), V[:, 1].max() - V[:, 1].min()); zc = float(max(np.percentile(rim[:, 2], 30 if level else at), V[:, 2].max() - 0.55 * wide))
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, zc), plane_no=(0, 0, 1), clear_inner=True); crumbs(bm)
    rims = [e for e in bm.edges if e.is_boundary]; rv = {v for e in rims for v in e.verts}
    for _ in range(0 if level else 7):  # the outline was drawn by hand across the mesh: take the teeth out of it
        new = {v: v.co * 0.5 + sum((e.other_vert(v).co for e in v.link_edges if e.is_boundary), Vector()) / max(1, sum(e.is_boundary for e in v.link_edges)) * 0.5 for v in rv}
        for v, p in new.items(): v.co = p if v.co.z > zc + 1e-4 else Vector((p.x, p.y, zc))
    if not level:  # round the outline down onto the seam, so no upright wall is left to show stretched colour
        R = np.array([v.co for v in rv]); R = R[:: max(1, len(R) // 300), :2]; P = np.array([v.co for v in bm.verts]); d = np.sqrt(np.concatenate([((P[i:i + 4000, None, :2] - R[None]) ** 2).sum(2).min(1) for i in range(0, len(P), 4000)])); f = np.clip(d / (0.20 * wide), 0, 1); f = np.sqrt(1 - (1 - f) ** 2)
        for v, k in zip(bm.verts, f): v.co.z = zc if v in rv else zc + max(0.0, v.co.z - zc) * float(k) + 1e-5
    faces, low = list(bm.faces), {}
    for v in list(bm.verts): low[v] = v if v in rv and v.co.z <= zc + 1e-3 else bm.verts.new((v.co.x, v.co.y, zc - (v.co.z - zc) * flat - 1e-4))
    for f in faces:
        c = [low[l.vert] for l in reversed(f.loops)]
        if len(set(c)) < 3 or all(v in rv for v in c): continue
        try: q = bm.faces.new(c)
        except ValueError: continue
        q.smooth = True; q.material_index = f.material_index
        for a, b in zip(q.loops, reversed(f.loops)): a.copy_from(b)
    for e in rims:
        l = e.link_loops[0] if e.link_loops else None
        if l is None: continue
        m = l.link_loop_next; c = [m.vert, l.vert, low[l.vert], low[m.vert]]; s = [m, l, l, m]; k = [i for i in range(4) if c[i] not in c[:i]]
        if len(k) < 3: continue
        try: f = bm.faces.new([c[i] for i in k])
        except ValueError: continue
        f.smooth = True; f.material_index = l.face.material_index
        for q, t in zip(f.loops, [s[i] for i in k]): q.copy_from(t)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.normal_update(); bm.to_mesh(ob.data); bm.free(); ob.data.update()
    V = grab(ob); size = np.ptp(V, 0); k = thick * size[:2].min() / max(size[2], 1e-6)  # what the cut took off the height is given back
    if not level and k > 1: V[:, 2] *= min(k, 2.2); ob.data.vertices.foreach_set("co", V.ravel()); ob.data.update()


def grab(ob): V = np.empty(len(ob.data.vertices) * 3, "f"); ob.data.vertices.foreach_get("co", V); return V.reshape(-1, 3)


def rim_of(ob):
    import bmesh
    bm = bmesh.new(); bm.from_mesh(ob.data); rim = np.array([v.co for v in bm.verts if any(e.is_boundary for e in v.link_edges)]); bm.free(); return rim


def edge_height(ob, P):
    """The height of the cut edge, carried smoothly across the piece."""
    rim = rim_of(ob); rim = rim[:: max(1, len(rim) // 320)]; z = np.empty(len(P), "f")
    for i in range(0, len(P), 4000): d = ((P[i:i + 4000, None, :2] - rim[None, :, :2]) ** 2).sum(2) + 1e-6; w = 1 / d ** 1.5; z[i:i + 4000] = (w * rim[None, :, 2]).sum(1) / w.sum(1)
    return z


def settle(ob):
    """Stand the piece level: only tilt and height change, never the shape."""
    rim = rim_of(ob); A = np.c_[rim[:, :2], np.ones(len(rim))]; k = np.linalg.lstsq(A, rim[:, 2], rcond=None)[0]; V = grab(ob); V[:, 2] -= V[:, 0] * k[0] + V[:, 1] * k[1] + k[2]; ob.data.vertices.foreach_set("co", V.ravel()); ob.data.update()


def dome(ob, r):
    """A helping of food slopes down to its plate: round the cut edge off over a share r of the width."""
    V = grab(ob); rim = rim_of(ob); z0 = float(np.percentile(rim[:, 2], 12)); R = rim[:: max(1, len(rim) // 400), :2]; wide = min(np.ptp(V[:, 0]), np.ptp(V[:, 1])); d = np.sqrt(np.concatenate([((V[i:i + 4000, None, :2] - R[None]) ** 2).sum(2).min(1) for i in range(0, len(V), 4000)]))
    f = np.clip(d / (r * wide), 0, 1); f = np.sqrt(1 - (1 - f) ** 2); V[:, 2] = z0 + np.maximum(V[:, 2] - z0, 0) * f + 0.05 * wide * f; ob.data.vertices.foreach_set("co", V.astype("f").ravel()); ob.data.update()


def straighten(ob, deep):
    """A roll that leans or hides its sides: lay its back level along X and keep only the round that can be seen."""
    import bmesh
    V = grab(ob); c = V[:, :2] - V[:, :2].mean(0); w, U = np.linalg.eigh(c.T @ c); ax = U[:, 1] * np.sign(U[0, 1]); V[:, :2] = np.c_[c @ ax, c @ np.array([-ax[1], ax[0]])]
    lo, hi = np.percentile(V[:, 0], (2, 98)); b = np.linspace(lo, hi, 15); X, Y, Z = [], [], []; half = (np.percentile(V[:, 1], 98) - np.percentile(V[:, 1], 2)) / 2
    for i in range(14):
        q = V[(V[:, 0] >= b[i]) & (V[:, 0] < b[i + 1])]
        if len(q) > 20: t = np.percentile(q[:, 2], 98); X.append((b[i] + b[i + 1]) / 2); Z.append(t); Y.append(np.median(q[q[:, 2] > t - 0.35 * half][:, 1]))
    x = np.clip(V[:, 0], lo, hi); V[:, 2] -= np.polyval(np.polyfit(X, Z, 2), x); V[:, 1] -= np.polyval(np.polyfit(X, Y, 2), x); ob.data.vertices.foreach_set("co", V.ravel()); ob.data.update()
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < -deep * half or abs(f.calc_center_median().y) > half * 1.02], context="FACES"); bm.faces.ensure_lookup_table()
    parts, todo = [], set(bm.faces)
    while todo:  # crumbs left behind by the cut
        st, g = [todo.pop()], []
        while st:
            f = st.pop(); g.append(f)
            for e in f.edges:
                for x_ in e.link_faces:
                    if x_ in todo: todo.discard(x_); st.append(x_)
        parts.append(g)
    big = max(parts, key=len); bmesh.ops.delete(bm, geom=[f for g in parts if g is not big for f in g], context="FACES"); bm.to_mesh(ob.data); bm.free(); ob.data.update()


def block(ob, deep, seed, rings=9):
    """A chopped chunk: the scanned skin on top, cut faces below it that a separate material fills in."""
    import bmesh
    from mathutils import noise
    bm = bmesh.new(); bm.from_mesh(ob.data); rims = [e for e in bm.edges if e.is_boundary]; rv = {v for e in rims for v in e.verts}; c = sum((v.co for v in bm.verts), Vector()) / len(bm.verts); z0 = min(v.co.z for v in rv) - deep; last = {v: v for v in rv}; side = 0
    near = {v: [e.other_vert(v) for e in v.link_edges if e.is_boundary] for v in rv}; even = {v: v.co.copy() for v in rv}
    for _ in range(14): even = {v: even[v] * 0.5 + sum((even[u] for u in near[v]), Vector()) / len(near[v]) * 0.5 for v in rv}  # a knife leaves a straight face, not the ragged line of the scan
    for v in rv: v.co = v.co.lerp(even[v], 0.8)
    z0 = min(v.co.z for v in rv) - deep
    for k in range(1, rings + 1):
        now = {}
        for v in rv:
            f = k / rings; p = v.co.lerp(even[v], min(1, f * 3.5)); p.z += (z0 - p.z) * f; out = Vector((p.x - c.x, p.y - c.y, 0)).normalized(); q = Vector((p.x * 2.2, p.y * 2.2, p.z * 7 + seed * 7)); p += out * (0.030 * noise.noise(q) + 0.02 * noise.noise(q * 4) - 0.04 * max(0, f - 0.8) * 2) * min(1, 3 * f); now[v] = bm.verts.new(p)
        for e in rims: l = e.link_loops[0]; a, b = l.vert, l.link_loop_next.vert; g = bm.faces.new((last[b], last[a], now[a], now[b])); g.smooth = True; g.material_index = side
        last = now
    m = bm.verts.new((c.x, c.y, z0))
    for e in rims: l = e.link_loops[0]; g = bm.faces.new((last[l.link_loop_next.vert], last[l.vert], m)); g.material_index = side
    bm.normal_update(); bm.to_mesh(ob.data); bm.free(); return side


def cap(ob):
    """A cut across a whole fish: the open ends are filled and get their own material."""
    import bmesh
    bm = bmesh.new(); bm.from_mesh(ob.data); n = len(bm.faces); rims = [e for e in bm.edges if e.is_boundary]; new = bmesh.ops.holes_fill(bm, edges=rims, sides=0)["faces"]; bmesh.ops.triangulate(bm, faces=new)
    for f in bm.faces[n:]: f.smooth = False
    bm.normal_update(); bm.to_mesh(ob.data); bm.free(); return n


def curl(ob, spine, turn):
    """Bend a piece along its spine into the C a shrimp makes when it cooks: the head stays straighter, the tail curls."""
    P = np.array(spine, float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u = np.linspace(0, t[-1], 400); S = np.c_[np.interp(u, t, P[:, 0]), np.interp(u, t, P[:, 1])]
    for _ in range(60): S[1:-1] = (S[:-2] + 2 * S[1:-1] + S[2:]) / 4
    T = np.gradient(S, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.c_[-T[:, 1], T[:, 0]]; V = grab(ob); D = ((V[:, None, :2] - S[None, ::4]) ** 2).sum(2); i = D.argmin(1) * 4; off = ((V[:, :2] - S[i]) * N[i]).sum(1); along = ((V[:, :2] - S[i]) * T[i]).sum(1)
    k = np.clip(0.35 + 1.3 * (u / u[-1]), 0, 1.35); k *= turn / k.sum(); a = -np.cumsum(k); d = np.c_[np.cos(a), np.sin(a)] * (u[1] - u[0]); C = np.cumsum(d, 0); M = np.c_[-np.sin(a), np.cos(a)]; W = np.c_[np.cos(a), np.sin(a)]
    V[:, :2] = C[i] + M[i] * off[:, None] + W[i] * along[:, None]; ob.data.vertices.foreach_set("co", V.astype("f").ravel()); ob.data.update()


def close(ob, drop, tuck):
    """Skirt: the rim continues down and a little inwards, so no hollow shell shows."""
    import bmesh
    bm = bmesh.new(); bm.from_mesh(ob.data); uvl = bm.loops.layers.uv.active; z0 = float(np.percentile([v.co.z for v in bm.verts if any(e.is_boundary for e in v.link_edges)], 15)) - drop; c = sum((v.co for v in bm.verts), Vector()) / len(bm.verts)
    seen, rims = set(), [e for e in bm.edges if e.is_boundary]; new = {}
    for e in rims:
        for v in e.verts:
            if v not in new: p = v.co.copy(); p.x += (c.x - p.x) * tuck; p.y += (c.y - p.y) * tuck; p.z = z0 if drop else p.z - 0.01; new[v] = bm.verts.new(p)
    for e in rims:
        l = e.link_loops[0]; a, b = l.vert, l.link_loop_next.vert; la, lb = l, l.link_loop_next; f = bm.faces.new((b, a, new[a], new[b])); f.smooth = True; f.material_index = l.face.material_index
        for q, t in zip(f.loops, (lb, la, la, lb)): q.copy_from(t)
    bm.normal_update(); bm.to_mesh(ob.data); bm.free()


def reach(s, a, b): return a + (b - a) * s


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; scans, lib, names = a[0], a[1], a[2:]; os.makedirs(lib, exist_ok=True)
    todo = [n for n in (names or PIECES) if names or not os.path.exists(f"{lib}/{n}.blend")]; by = {}
    for n in todo: by.setdefault(PIECES[n]["scan"], []).append(n)
    for key, ns in by.items():
        for n in ns:
            t = time.time()
            try:
                bpy.ops.wm.open_mainfile(filepath=f"{scans}/flat/{key}.blend", load_ui=False); s = bpy.context.scene; src = s.objects[key]; sp = dict(PIECES[n], name=n); me, ims = cut(src, sp)
                ob = bpy.data.objects.new(n, me); s.collection.objects.link(ob); bpy.data.objects.remove(src); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
                if len(me.polygons) > sp.get("faces", 14000): m = ob.modifiers.new("d", "DECIMATE"); m.ratio = sp.get("faces", 14000) / len(me.polygons); bpy.ops.object.modifier_apply(modifier="d")
                if "roll" in sp: straighten(ob, sp["roll"])
                if "curl" in sp: curl(ob, *sp["curl"])
                if sp.get("settle"): settle(ob)
                if sp.get("dome"): dome(ob, sp["dome"])
                ob.data.shade_smooth(); co = np.array([v.co for v in ob.data.vertices]); lo, hi = co.min(0), co.max(0)
                rot = math.radians(sp.get("rot", 0)); ob.data.transform(Matrix.Rotation(rot, 4, "Z") @ Matrix.Translation(-Vector([float(v) for v in ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2])]))); co = np.array([v.co for v in ob.data.vertices]); size = (co.max(0) - co.min(0))[:2].max(); k = sp["size"] / size; kz = k * sp.get("tall", 1.0)
                ob.data.transform(Matrix.Diagonal((k, k, kz, 1))); how = sp.get("close", "open" if sp.get("whole") else "skirt")
                if how == "mirror": mirror(ob, sp.get("flat", 0.8), "roll" in sp, sp.get("at", 86), sp.get("thick", 0.55))
                elif how == "block": seen = len(ob.data.polygons); block(ob, sp.get("deep", 0.38), len(n) + ord(n[-1]))
                elif how == "cap": seen = cap(ob)
                elif how == "skirt": close(ob, sp.get("skirt", 0.03), sp.get("tuck", 0.12))
                if sp.get("centre", True): co = np.array([v.co for v in ob.data.vertices]); mid = (co.max(0) + co.min(0)) / 2; ob.data.transform(Matrix.Translation(-Vector([float(v) for v in mid])))
                keep = np.zeros(len(ob.data.polygons), "i"); ob.data.polygons.foreach_get("material_index", keep); ob.data.materials.clear()
                for i, im in enumerate(ims):
                    m = bpy.data.materials.new(f"scan_{n}_{i}"); m.use_nodes = True; m.node_tree.nodes.clear(); ob.data.materials.append(m)
                    if im: x = m.node_tree.nodes.new("ShaderNodeTexImage"); x.name = "photo"; x.image = im
                    elif "paint" in ob.data.color_attributes: x = m.node_tree.nodes.new("ShaderNodeVertexColor"); x.name = "photo"; x.layer_name = "paint"
                if how in ("block", "cap"): ob.data.materials.append(bpy.data.materials.new("cut_side")); keep[seen:] = len(ob.data.materials) - 1
                ob.data.polygons.foreach_set("material_index", keep)
                used = {p.material_index for p in ob.data.polygons}
                bpy.data.libraries.write(f"{lib}/{n}.blend", {ob}, fake_user=True, compress=True)
                co = np.array([v.co for v in ob.data.vertices]); print("PIECE", n, "faces", len(ob.data.polygons), "size", (co.max(0) - co.min(0)).round(2).tolist(), "photos", len(used), round(time.time() - t, 1), "s", flush=True)
            except Exception: print("PIECEFAIL", n, traceback.format_exc()[-500:], flush=True)
