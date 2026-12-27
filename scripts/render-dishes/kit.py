"""Procedural Filipino-food kit for Blender 5.2.

Units: 1 Blender unit = 10 cm, so gravity is 98.1 units/s^2 and every simulation runs at true scale.
"""
import hashlib, json, math, os, random, time
import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector, noise
from mathutils.bvhtree import BVHTree

ASSETS = os.environ.get("ULAM_ASSETS", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets"))
G = 98.1
_t = [time.time()]


def stage(msg):
    now = time.time(); print(f"[{now - _t[0]:6.1f}s] {msg}", flush=True); _t[0] = now


# ---------------------------------------------------------------- scene
def reset(seed=1):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(seed); np.random.seed(seed)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.gravity = (0, 0, -G)
    s.render.fps = 24
    s.view_settings.view_transform = "Khronos PBR Neutral"
    s.view_settings.exposure = 0.25
    return s


def use_device(kind):
    """kind: OPTIX, CUDA or CPU."""
    s = bpy.context.scene
    p = bpy.context.preferences.addons["cycles"].preferences
    if kind == "CPU":
        s.cycles.device = "CPU"
        return
    p.compute_device_type = kind
    p.get_devices()
    for d in p.devices:
        d.use = d.type == kind
    s.cycles.device = "GPU"


def quality(samples=96, res=(1024, 1024), pct=100, bounces=8, threshold=0.03):
    s = bpy.context.scene; c = s.cycles
    c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = threshold
    c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_use_gpu = False
    c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    c.max_bounces = bounces; c.diffuse_bounces = 3; c.glossy_bounces = 4
    c.transmission_bounces = bounces; c.transparent_max_bounces = 12; c.volume_bounces = 1
    c.caustics_reflective = False; c.caustics_refractive = False
    c.sample_clamp_indirect = 4; c.blur_glossy = 0.6
    c.use_light_tree = True
    s.render.resolution_x, s.render.resolution_y = res
    s.render.resolution_percentage = pct
    s.render.use_persistent_data = True


# ---------------------------------------------------------------- shader graphs
class Mat:
    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.t.nodes.clear()

    def n(self, kind, ins=None, **props):
        node = self.t.nodes.new("ShaderNode" + kind)
        for k, v in props.items():
            setattr(node, k, v)
        for k, v in (ins or {}).items():
            self.put(node.inputs[k], v)
        return node

    def put(self, sock, v):
        if isinstance(v, bpy.types.Node):
            v = v.outputs[0]
        if isinstance(v, bpy.types.NodeSocket):
            self.t.links.new(v, sock)
        else:
            if sock.type == "RGBA" and len(v) == 3:
                v = (*v, 1)
            sock.default_value = v

    def ramp(self, fac, stops, interp="LINEAR"):
        r = self.n("ValToRGB", {"Fac": fac})
        e = r.color_ramp.elements
        while len(e) < len(stops):
            e.new(0.5)
        for el, (p, c) in zip(e, stops):
            el.position = p
            el.color = (c, c, c, 1) if isinstance(c, (int, float)) else (*c, 1)
        r.color_ramp.interpolation = interp
        return r

    def math(self, op, a, b=0.0, clamp=False):
        return self.n("Math", {0: a, 1: b}, operation=op, use_clamp=clamp)

    def mix(self, fac, a, b, blend="MIX"):
        node = self.t.nodes.new("ShaderNodeMix")
        node.data_type = "RGBA"; node.blend_type = blend
        self.put(node.inputs[0], fac); self.put(node.inputs[6], a); self.put(node.inputs[7], b)
        return node.outputs[2]

    def noise(self, vec, scale, detail=5, rough=0.55, distort=0.0):
        return self.n("TexNoise", {"Vector": vec, "Scale": scale, "Detail": detail, "Roughness": rough, "Distortion": distort}).outputs[0]

    def voronoi(self, vec, scale, feature="F1"):
        return self.n("TexVoronoi", {"Vector": vec, "Scale": scale}, feature=feature).outputs[0]

    def obj(self):
        return self.n("TexCoord").outputs["Object"]

    def pos(self):
        return self.n("NewGeometry").outputs["Position"]

    def attr(self, name):
        return self.n("Attribute", attribute_name=name)

    def scaled(self, vec, s):
        return self.n("Mapping", {"Vector": vec, "Scale": s})

    def bump(self, height, dist, strength=1.0, normal=None):
        ins = {"Height": height, "Distance": dist, "Strength": strength}
        if normal is not None:
            ins["Normal"] = normal
        return self.n("Bump", ins)

    def out(self, surface=None, volume=None):
        o = self.n("OutputMaterial")
        if surface is not None: self.put(o.inputs["Surface"], surface)
        if volume is not None: self.put(o.inputs["Volume"], volume)
        return self.m

    def principled(self, **k):
        names = {"base": "Base Color", "rough": "Roughness", "metal": "Metallic", "ior": "IOR", "alpha": "Alpha", "normal": "Normal",
                 "sss": "Subsurface Weight", "sss_r": "Subsurface Radius", "sss_s": "Subsurface Scale", "spec": "Specular IOR Level",
                 "trans": "Transmission Weight", "coat": "Coat Weight", "coat_rough": "Coat Roughness", "coat_normal": "Coat Normal",
                 "sheen": "Sheen Weight", "emit": "Emission Color", "emit_s": "Emission Strength"}
        return self.n("BsdfPrincipled", {names[a]: v for a, v in k.items()})


def tex_material(name, base, scale=1.0, rot=0.0, tint=(1, 1, 1), rough_mul=1.0, bump=0.02, coat=0.0, bright=1.0, matte=0.0):
    """Image-textured surface from the CC0 maps, box-free planar mapping in object XY."""
    M = Mat(name)
    vec = M.n("Mapping", {"Vector": M.obj(), "Scale": (scale,) * 3, "Rotation": (0, 0, rot)})
    def img(kind, data=True):
        i = M.n("TexImage", {"Vector": vec})
        i.image = bpy.data.images.load(os.path.join(ASSETS, "tex", f"{base}_{kind}.jpg"), check_existing=True)
        if data: i.image.colorspace_settings.name = "Non-Color"
        return i
    col = M.mix(1.0, img("Diffuse", False), tuple(c * bright for c in tint), "MULTIPLY")
    rough = M.math("MULTIPLY", img("Rough"), rough_mul, True)
    if matte: rough = M.math("MAXIMUM", rough, matte)  # polished grain glitters where it faces a lamp
    nor = M.n("NormalMap", {"Color": img("nor_gl"), "Strength": 1.0})
    b = M.bump(img("Displacement"), bump, 0.6, nor)
    return M.out(M.principled(base=col, rough=rough, normal=b, coat=coat, coat_rough=0.25))


# ---------------------------------------------------------------- mesh helpers
def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def mesh_obj(name, verts, faces, mat=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    if smooth:
        me.shade_smooth()
    if mat: me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))


def lathe(name, prof, mat, seg=128):
    """Revolve (r, z) points about Z. A radius of 0 closes the end."""
    verts, faces, rings = [], [], []
    for r, z in prof:
        if r <= 1e-6:
            rings.append([len(verts)]); verts.append((0, 0, z))
        else:
            rings.append(list(range(len(verts), len(verts) + seg)))
            verts += [(r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z) for i in range(seg)]
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            if len(a) == 1 and len(b) > 1: faces.append((a[0], b[j], b[i]))
            elif len(b) == 1 and len(a) > 1: faces.append((a[i], a[j], b[0]))
            elif len(a) > 1: faces.append((a[i], a[j], b[j], b[i]))
    return mesh_obj(name, verts, faces, mat)


def smooth_profile(pts, steps=8):
    """Catmull-Rom through (r, z) points."""
    p = [np.array(x, float) for x in pts]
    p = [2 * p[0] - p[1], *p, 2 * p[-1] - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        for k in range(steps):
            t = k / steps
            out.append(0.5 * ((2 * p[i]) + (-p[i - 1] + p[i + 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t
                              + (-p[i - 1] + 3 * p[i] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    out.append(p[-2])
    return [(max(0.0, float(r)), float(z)) for r, z in out]


def tube(name, pts, radii, mat, seg=20, cap=True, squash=1.0):
    """Sweep a circle along points with parallel transport."""
    P = [Vector(p) for p in pts]
    verts, faces = [], []
    t0 = (P[1] - P[0]).normalized()
    u = t0.orthogonal().normalized()
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        u = (u - t * u.dot(t)).normalized(); v = t.cross(u)
        for k in range(seg):
            a = 2 * math.pi * k / seg
            verts.append(p + (u * math.cos(a) + v * math.sin(a) * squash) * radii[i])
    for i in range(len(P) - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            faces.append((a, b, b + seg, a + seg))
    if cap:
        for start, flip in ((0, True), ((len(P) - 1) * seg, False)):
            c = len(verts); verts.append(P[0] if start == 0 else P[-1])
            for k in range(seg):
                a, b = start + k, start + (k + 1) % seg
                faces.append((c, b, a) if flip else (c, a, b))
    return mesh_obj(name, verts, faces, mat)


def bez(a, b, c, d, n):
    a, b, c, d = map(Vector, (a, b, c, d))
    return [((1 - t) ** 3) * a + 3 * ((1 - t) ** 2) * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d for t in (i / (n - 1) for i in range(n))]


def interp(xs, ys, x):
    return float(np.interp(x, xs, ys))


def apply_mods(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    old = ob.data; ob.data = me
    bpy.data.meshes.remove(old)
    return ob


def blob(name, ellipsoids, mat, voxel=0.03, smooth=8):
    """Union of ellipsoids (centre, radii, euler) fused by voxel remesh: organic meat shapes."""
    verts, faces = [], []
    for c, r, e in ellipsoids:
        base = len(verts); nu, nv = 24, 14
        R = Euler(e).to_matrix()
        for j in range(nv + 1):
            for i in range(nu):
                th, ph = math.pi * j / nv, 2 * math.pi * i / nu
                p = Vector((r[0] * math.sin(th) * math.cos(ph), r[1] * math.sin(th) * math.sin(ph), r[2] * math.cos(th)))
                verts.append(R @ p + Vector(c))
        for j in range(nv):
            for i in range(nu):
                a, b = base + j * nu + i, base + j * nu + (i + 1) % nu
                faces.append((a, a + nu, b + nu, b))
    ob = mesh_obj(name, verts, faces, mat)
    m = ob.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = voxel
    s = ob.modifiers.new("s", "SMOOTH"); s.iterations = smooth; s.factor = 0.5
    apply_mods(ob); ob.data.shade_smooth()
    return ob


def block(name, w, d, h, mat, power=5.0, n=44):
    """Knife-cut chunk: a superellipsoid, square-sided with soft corners."""
    sp = lambda t: math.copysign(abs(t) ** (2 / power), t)
    V, F = [], []; m = n // 2
    for j in range(m + 1):
        th = math.pi * (j / m - 0.5)
        for i in range(n):
            a = 2 * math.pi * i / n
            V.append((w * sp(math.cos(th)) * sp(math.cos(a)), d * sp(math.cos(th)) * sp(math.sin(a)), h * sp(math.sin(th))))
    for j in range(m):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n; F.append((a, b, b + n, a + n))
    ob = mesh_obj(name, V, F, mat)
    r = ob.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; small = min(w, d, h) < 0.1
    r.voxel_size = min(w, d, h) * 0.2 if small else 0.018
    s = ob.modifiers.new("s", "SMOOTH"); s.iterations = 1 if small else 5; s.factor = 0.5
    apply_mods(ob); ob.data.shade_smooth()
    return ob


def lump(ob, layers, seed=0):
    """Displace vertices along normals by fractal noise. layers: (amplitude, scale[, stretch])."""
    me = ob.data
    off = Vector((seed * 7.31, seed * 3.77, seed * 1.93))
    normals = [v.normal.copy() for v in me.vertices]
    for v, nrm in zip(me.vertices, normals):
        d = 0.0
        for layer in layers:
            amp, sc = layer[0], layer[1]
            p = Vector(v.co)
            if len(layer) > 2: p = Vector((p.x * layer[2][0], p.y * layer[2][1], p.z * layer[2][2]))
            d += amp * noise.noise(p * sc + off)
        v.co += nrm * d
    me.update()
    return ob


def subdiv(ob, levels=1):
    m = ob.modifiers.new("sub", "SUBSURF"); m.levels = m.render_levels = levels
    return ob


def paint(ob, name, fn):
    """Per-vertex float attribute from fn(co, index)."""
    a = ob.data.attributes.new(name, "FLOAT", "POINT")
    a.data.foreach_set("value", [float(fn(v.co, i)) for i, v in enumerate(ob.data.vertices)])


def copy_of(ob, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    c = link(ob.copy())
    c.location = loc; c.rotation_euler = rot
    c.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    return c


def scatter(name, proto, xforms):
    """Instance proto at (loc, quaternion, scale) through geometry nodes; cheap for tens of thousands."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(x[0]) for x in xforms], [], [])
    r = me.attributes.new("rot", "FLOAT_VECTOR", "POINT")
    r.data.foreach_set("vector", np.array([tuple(x[1].to_euler()) for x in xforms], "f").ravel())
    s = me.attributes.new("sc", "FLOAT", "POINT")
    s.data.foreach_set("value", np.array([x[2] for x in xforms], "f"))
    ob = link(bpy.data.objects.new(name, me))
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links
    gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    inst = N.new("GeometryNodeInstanceOnPoints"); info = N.new("GeometryNodeObjectInfo")
    info.inputs["Object"].default_value = proto; info.inputs["As Instance"].default_value = True
    ra, sa = N.new("GeometryNodeInputNamedAttribute"), N.new("GeometryNodeInputNamedAttribute")
    ra.data_type = "FLOAT_VECTOR"; ra.inputs["Name"].default_value = "rot"
    sa.data_type = "FLOAT"; sa.inputs["Name"].default_value = "sc"
    e2r = N.new("FunctionNodeEulerToRotation")
    L.new(gi.outputs[0], inst.inputs["Points"]); L.new(info.outputs["Geometry"], inst.inputs["Instance"])
    L.new(ra.outputs[0], e2r.inputs[0]); L.new(e2r.outputs[0], inst.inputs["Rotation"])
    L.new(sa.outputs[0], inst.inputs["Scale"]); L.new(inst.outputs[0], go.inputs[0])
    ob.modifiers.new("gn", "NODES").node_group = ng
    proto.hide_render = True; proto.location = (0, 0, -50)
    return ob


def bvh(obs):
    """World-space BVH of several objects."""
    dg = bpy.context.evaluated_depsgraph_get()
    V, F = [], []
    for ob in obs:
        ev = ob.evaluated_get(dg); me = ev.to_mesh(); b = len(V)
        V += [ob.matrix_world @ v.co for v in me.vertices]
        F += [tuple(b + i for i in p.vertices) for p in me.polygons]
        ev.to_mesh_clear()
    return BVHTree.FromPolygons(V, F)


# ---------------------------------------------------------------- rigid bodies
def body(ob, kind="ACTIVE", shape="CONVEX_HULL", mass=0.05, friction=0.6, bounce=0.05, margin=0.004, damp=(0.1, 0.3)):
    s = bpy.context.scene
    if not s.rigidbody_world:
        bpy.ops.rigidbody.world_add()
        s.rigidbody_world.substeps_per_frame = 12
        s.rigidbody_world.solver_iterations = 20
    if not s.rigidbody_world.collection:
        s.rigidbody_world.collection = bpy.data.collections.new("rb")
    bpy.context.view_layer.objects.active = ob
    if ob.name not in s.rigidbody_world.collection.objects:
        s.rigidbody_world.collection.objects.link(ob)
    r = ob.rigid_body
    r.type = kind; r.collision_shape = shape; r.mass = mass; r.friction = friction; r.restitution = bounce
    r.use_margin = True; r.collision_margin = margin; r.linear_damping, r.angular_damping = damp
    return ob


def proxy(ob, faces=260):
    """Low-poly twin used only for collisions."""
    p = link(ob.copy()); p.data = ob.data.copy(); p.name = ob.name + "_px"; p.modifiers.clear(); p.hide_render = True
    n = len(p.data.polygons)
    if n > faces:
        d = p.modifiers.new("d", "DECIMATE"); d.ratio = faces / n
        apply_mods(p)
    return p


CACHE = os.path.join(os.path.dirname(ASSETS), "work", "poses")


def settle(active, frames=90, key=None):
    """Run the rigid-body simulation, then freeze the objects where they came to rest.

    With a key, the resting poses are cached until the starting poses or shapes change.
    """
    s = bpy.context.scene
    bpy.context.view_layer.update()
    sig = hashlib.md5(json.dumps([[round(c, 3) for r in o.matrix_world for c in r] + [len(o.data.vertices)]
                                  for o in s.rigidbody_world.collection.objects] + [frames]).encode()).hexdigest()
    path = os.path.join(CACHE, f"{key}_{sig}.json") if key else None
    if path and os.path.exists(path):
        mats = [Matrix(m) for m in json.load(open(path))]
    else:
        s.frame_start, s.frame_end = 1, frames
        s.rigidbody_world.point_cache.frame_end = frames
        for f in range(1, frames + 1): s.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        mats = [ob.evaluated_get(dg).matrix_world.copy() for ob in active]
        if path:
            os.makedirs(CACHE, exist_ok=True); json.dump([[list(r) for r in m] for m in mats], open(path, "w"))
    for ob in list(s.rigidbody_world.collection.objects):
        s.rigidbody_world.collection.objects.unlink(ob)
    bpy.ops.rigidbody.world_remove()
    s.frame_set(1)
    for ob, m in zip(active, mats): ob.matrix_world = m
    bpy.context.view_layer.update()
    return active


def centred_proxy(ob, faces=120):
    """Collision twin whose origin is the volume centroid (Bullet uses the origin as centre of mass)."""
    bpy.context.view_layer.update()
    q = proxy(ob, faces); me = q.data; vol, c = 0.0, Vector()
    me.calc_loop_triangles()
    for t in me.loop_triangles:
        a, b, d = (me.vertices[i].co for i in t.vertices)
        w = a.dot(b.cross(d)); vol += w; c += (a + b + d) / 4 * w
    ctr = c / vol if abs(vol) > 1e-9 else sum((v.co for v in me.vertices), Vector()) / len(me.vertices)
    me.transform(Matrix.Translation(-ctr)); q.matrix_world = ob.matrix_world @ Matrix.Translation(ctr)
    q["c"] = tuple(ctr)
    return q


def drop(objs, frames, key, faces=120, **kw):
    """Let detailed objects fall and come to rest, simulated through centred proxies."""
    px = []
    for o in objs:
        q = centred_proxy(o, faces); px.append(body(q, **{**kw, **o.get("rb", {})}))
    settle(px, frames, key)
    for o, q in zip(objs, px):
        o.matrix_world = q.matrix_world @ Matrix.Translation(-Vector(q["c"])); bpy.data.objects.remove(q)
    bpy.context.view_layer.update()
    lost = [o for o in objs if o.matrix_world.translation.z < -0.5]  # bounced out of the dish
    for o in lost: objs.remove(o); bpy.data.objects.remove(o)
    if lost: print("REMOVED", len(lost), "that fell off the table", flush=True)
    return objs


# ---------------------------------------------------------------- light and camera
def world(hdri, strength=1.0, rot=0.0, cam_strength=None):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w
    w.use_nodes = True; t = w.node_tree; t.nodes.clear()
    tc, mp, env, bg, out = (t.nodes.new("ShaderNode" + k) for k in ("TexCoord", "Mapping", "TexEnvironment", "Background", "OutputWorld"))
    env.image = bpy.data.images.load(os.path.join(ASSETS, "hdri", hdri + ".hdr"))
    mp.inputs["Rotation"].default_value = (0, 0, rot)
    t.links.new(tc.outputs["Generated"], mp.inputs[0]); t.links.new(mp.outputs[0], env.inputs[0])
    t.links.new(env.outputs[0], bg.inputs[0]); t.links.new(bg.outputs[0], out.inputs[0])
    bg.inputs[1].default_value = strength
    if cam_strength is not None:
        lp, mx = t.nodes.new("ShaderNodeLightPath"), t.nodes.new("ShaderNodeMix")
        mx.inputs[2].default_value = strength; mx.inputs[3].default_value = cam_strength
        t.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); t.links.new(mx.outputs[0], bg.inputs[1])


def area(loc, target, power, size=3.0, color=(1, 1, 1), size_y=None):
    l = bpy.data.lights.new("area", "AREA"); l.energy = power; l.color = color; l.size = size
    if size_y: l.shape = "RECTANGLE"; l.size_y = size_y
    ob = link(bpy.data.objects.new("area", l)); ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return ob


def camera(loc, target, lens=70, fstop=4.0, focus=None):
    """fstop is quoted for the real-size scene; Blender's sensor maths expects metres, hence the /10."""
    c = bpy.data.cameras.new("cam"); c.lens = lens; c.clip_end = 500
    c.dof.use_dof = True; c.dof.aperture_fstop = fstop / 10; c.dof.aperture_blades = 9
    ob = link(bpy.data.objects.new("cam", c)); ob.location = loc
    t = link(bpy.data.objects.new("aim", None)); t.location = target
    k = ob.constraints.new("TRACK_TO"); k.target = t; k.track_axis = "TRACK_NEGATIVE_Z"; k.up_axis = "UP_Y"
    f = link(bpy.data.objects.new("focus", None)); f.location = focus or target
    c.dof.focus_object = f
    bpy.context.scene.camera = ob
    return ob, t, f


def table(tex="wood_table_worn", scale=0.09, rot=0.3, size=60, **k):
    ob = mesh_obj("table", [(-size, -size, 0), (size, -size, 0), (size, size, 0), (-size, size, 0)], [(0, 1, 2, 3)],
                  tex_material("table", tex, scale, rot, **k), smooth=False)
    return ob


def render(path, fmt="PNG"):
    s = bpy.context.scene
    s.render.image_settings.file_format = fmt
    if fmt == "JPEG": s.render.image_settings.quality = 92
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------- food materials
def adobo_skin():
    M = Mat("adobo_skin"); o = M.obj()
    big = M.noise(o, 2.2, 6, 0.6, 0.6)
    col = M.ramp(big, [(0.28, (0.050, 0.011, 0.003)), (0.44, (0.150, 0.036, 0.007)), (0.58, (0.30, 0.085, 0.014)), (0.76, (0.46, 0.165, 0.030))])
    streak = M.noise(M.scaled(o, (3, 9, 9)), 1.6, 5, 0.65, 1.2)
    col = M.mix(M.ramp(streak, [(0.50, 0.0), (0.72, 0.85)]), col, (0.075, 0.016, 0.004))
    z = M.n("SeparateXYZ", {0: M.pos()}).outputs[2]
    wet = M.n("MapRange", {"Value": z, "From Min": M.n("Value").outputs[0], "From Max": 1.1, "To Min": 1.0, "To Max": 0.0})
    M.wet = wet
    wet.inputs["From Min"].default_value = 0.55
    M.t.links.remove(wet.inputs["From Min"].links[0])
    col = M.mix(M.math("MULTIPLY", wet, 0.7), col, (0.055, 0.013, 0.004))
    foll = M.ramp(M.voronoi(o, 15), [(0.0, 1.0), (0.22, 0.0)])
    b1 = M.bump(M.noise(o, 9, 6, 0.62, 0.4), 0.035, 0.7)
    b2 = M.bump(foll, 0.012, 0.6, b1)
    b3 = M.bump(M.noise(M.scaled(o, (1.2, 5, 5)), 10, 4, 0.6, 0.8), 0.012, 0.6, b2)
    smooth = M.bump(M.noise(o, 5, 3), 0.02, 0.4)
    ro = M.ramp(M.noise(o, 6, 4), [(0.3, 0.24), (0.7, 0.46)])
    return M.out(M.principled(base=col, rough=ro, normal=b3, sss=0.08, sss_r=(1.0, 0.35, 0.12), sss_s=0.05,
                              coat=0.55, coat_rough=0.10, coat_normal=smooth))


def sauce_mat(name, deep, thin, rough=0.045, bump=0.01, thickness=0.12, fleck=None):
    """Opaque reduced sauce: colour lightens where the attribute 'thin' says it is a film."""
    M = Mat(name); M.m["sauce"] = 1; p = M.pos()
    t = M.attr("thin").outputs["Fac"]
    n = M.noise(p, 3.0, 5, 0.6, 0.8)
    col = M.mix(M.math("ADD", M.math("MULTIPLY", n, 0.35), t, True), deep, thin)
    if fleck:
        f = M.ramp(M.voronoi(p, 26), [(0.05, 1.0), (0.12, 0.0)])
        col = M.mix(M.math("MULTIPLY", f, M.ramp(M.noise(p, 7), [(0.5, 0.0), (0.6, 0.8)])), col, fleck)
    b = M.bump(M.noise(p, 5, 3, 0.5), bump, 0.6)
    return M.out(M.principled(base=col, rough=rough, normal=b, sss=0.08, sss_r=(1, 0.3, 0.1), sss_s=thickness, spec=0.5, coat=0.4, coat_rough=0.02))


def rice_mat():
    M = Mat("rice")
    r = M.n("ObjectInfo").outputs["Random"]
    col = M.mix(r, (0.84, 0.77, 0.63), (0.94, 0.90, 0.80))
    return M.out(M.principled(base=col, rough=0.38, sss=0.85, sss_r=(1.0, 0.85, 0.62), sss_s=0.05, coat=0.2, coat_rough=0.25, emit=(1.0, 0.86, 0.66), emit_s=0.075))


def ceramic(name, col, rim=None, z=0.0, speck=0.0, rough=0.16, rim_h=0.05, rim_r=None):
    M = Mat(name); o = M.obj()
    c = M.mix(M.math("MULTIPLY", M.noise(o, 1.6, 4), 0.35), col, tuple(x * 0.72 for x in col))
    if speck:
        sp = M.ramp(M.voronoi(o, 16), [(0.05, 1.0), (0.09, 0.0)])
        c = M.mix(M.math("MULTIPLY", sp, speck), c, (0.05, 0.03, 0.02))
    if rim:
        h = M.n("SeparateXYZ", {0: o}).outputs[2]
        wob = M.math("ADD", h, M.math("MULTIPLY", M.math("SUBTRACT", M.noise(o, 3, 3), 0.5), 0.05))
        lo = z - rim_h
        if rim_r:
            xyz = M.n("SeparateXYZ", {0: o}); lo = rim_r
            wob = M.math("ADD", M.math("SQRT", M.math("ADD", M.math("POWER", xyz.outputs[0], 2.0), M.math("POWER", xyz.outputs[1], 2.0))),
                         M.math("MULTIPLY", M.math("SUBTRACT", M.noise(o, 5, 3), 0.5), 0.02))
        c = M.mix(M.n("MapRange", {"Value": wob, "From Min": lo, "From Max": lo + 0.012}), c, rim)
    b = M.bump(M.noise(o, 2.5, 3), 0.012, 0.35)
    return M.out(M.principled(base=c, rough=rough, normal=b, coat=0.6, coat_rough=0.05))


def leaf_mat(name, dark, light, rough=0.35, vein=(0.35, 0.42, 0.16), veins=26.0, trans=0.25, dry=0.0, sheen=0.2):
    """Leaves use UVs: u along the midrib, v across (0.5 = midrib)."""
    M = Mat(name); M.m["leaf"] = 1; uv = M.n("TexCoord").outputs["UV"]
    s = M.n("SeparateXYZ", {0: uv}); u, v = s.outputs[0], s.outputs[1]
    d = M.math("ABSOLUTE", M.math("SUBTRACT", v, 0.5))
    phase = M.math("SUBTRACT", M.math("MULTIPLY", u, veins), M.math("MULTIPLY", d, veins * 0.8))
    w = M.math("ABSOLUTE", M.math("SINE", M.math("MULTIPLY", phase, math.pi)))
    line = M.ramp(w, [(0.0, 1.0), (0.16, 0.0)])
    mid = M.ramp(d, [(0.0, 1.0), (0.022, 0.0)])
    n = M.noise(M.obj(), 4, 6, 0.65, 0.4)
    col = M.mix(n, dark, light)
    if dry: col = M.mix(M.math("MULTIPLY", M.ramp(M.noise(M.obj(), 2.0, 5), [(0.4, 0.0), (0.7, 1.0)]), dry), col, (0.22, 0.12, 0.04))
    col = M.mix(M.math("MULTIPLY", line, 0.35), col, vein)
    col = M.mix(M.math("MULTIPLY", mid, 0.8), col, vein)
    b = M.bump(M.math("ADD", M.math("MULTIPLY", line, 0.5), mid), 0.012, 0.6)
    b = M.bump(M.noise(M.obj(), 18, 4), 0.004, 0.5, b)
    p = M.principled(base=col, rough=M.math("ADD", rough, M.math("MULTIPLY", M.math("SUBTRACT", M.noise(M.obj(), 7, 4), 0.5), 0.30)), normal=b, coat=sheen, coat_rough=0.2)
    tr = M.n("BsdfTranslucent", {"Color": M.mix(0.5, col, light)})
    return M.out(M.n("MixShader", {0: trans, 1: p, 2: tr}))


def glossy_veg(name, a, b_, rough=0.18, bump=0.006, sss=0.2, scale=3.0, coat=0.7):
    M = Mat(name); o = M.obj()
    col = M.mix(M.ramp(M.noise(o, scale, 5, 0.6, 0.5), [(0.35, 0.0), (0.65, 1.0)]), a, b_)
    return M.out(M.principled(base=col, rough=rough, normal=M.bump(M.noise(o, 11, 4), bump, 0.5), sss=sss,
                              sss_r=(1, 0.6, 0.25), sss_s=0.05, coat=coat, coat_rough=0.05))


def pepper_mat():
    M = Mat("pepper"); o = M.obj()
    v = M.voronoi(o, 28, "DISTANCE_TO_EDGE")
    col = M.ramp(v, [(0.0, (0.012, 0.007, 0.004)), (0.25, (0.055, 0.030, 0.016))])
    return M.out(M.principled(base=col, rough=0.45, normal=M.bump(v, 0.02, 0.9), coat=0.4, coat_rough=0.12))


def garlic_mat():
    M = Mat("garlic"); o = M.obj()
    col = M.ramp(M.noise(o, 4, 5, 0.6), [(0.3, (0.62, 0.33, 0.10)), (0.55, (0.74, 0.50, 0.22)), (0.75, (0.36, 0.14, 0.03))])
    return M.out(M.principled(base=col, rough=0.3, normal=M.bump(M.noise(o, 12, 4), 0.01, 0.5), sss=0.5, sss_r=(1, 0.6, 0.25), sss_s=0.08, coat=0.6, coat_rough=0.08))


def oil_mat(tint=(0.95, 0.55, 0.12)):
    M = Mat("oil")
    g = M.principled(base=tint, rough=0.02, trans=1.0, ior=1.47)
    t = M.n("BsdfTransparent", {"Color": tint})
    lp = M.n("LightPath").outputs["Is Shadow Ray"]
    return M.out(M.n("MixShader", {0: lp, 1: g, 2: t}))


# ---------------------------------------------------------------- food geometry
def bone_mat():
    M = Mat("bone"); o = M.obj()
    n = M.noise(o, 6, 5, 0.6)
    x = M.n("SeparateXYZ", {0: o}).outputs[0]
    stain = M.n("MapRange", {"Value": x, "From Min": 0.05, "From Max": 0.36})
    col = M.mix(stain, M.ramp(n, [(0.3, (0.62, 0.46, 0.30)), (0.7, (0.78, 0.66, 0.50))]), (0.22, 0.075, 0.025))
    return M.out(M.principled(base=col, rough=0.32, normal=M.bump(M.noise(o, 16, 4), 0.012, 0.6), sss=0.4, sss_r=(1, 0.6, 0.35), sss_s=0.06, coat=0.6, coat_rough=0.1))


def drumstick(mat, bone, seed=0, fat=1.0):
    """Lies along +X: bare knuckle at x=0, meaty end at x=1.16 (11.6 cm)."""
    xs = [0.255, 0.262, 0.285, 0.33, 0.42, 0.54, 0.68, 0.82, 0.94, 1.04, 1.11, 1.15, 1.16]
    ys = [0.050, 0.092, 0.112, 0.112, 0.135, 0.200, 0.285, 0.335, 0.335, 0.275, 0.180, 0.080, 0.004]
    prof = smooth_profile([(y * (fat if x > 0.4 else 1), x) for x, y in zip(xs, ys)], 9)
    pts = [(x, 0.05 * math.sin(3 * x + seed), 0.07 * math.sin(math.pi * max(0, x - 0.25) / 0.9)) for _, x in prof]
    ob = tube("drum", pts, [r for r, _ in prof], mat, seg=72, squash=0.84)
    subdiv(ob, 1); apply_mods(ob)
    lump(ob, [(0.10, 1.7), (0.032, 4.2), (0.020, 7.0, (0.45, 1.5, 1.5)), (0.007, 15)], seed)
    B = [(0.0, 0.012), (0.03, 0.062), (0.09, 0.066), (0.15, 0.052), (0.24, 0.047), (0.36, 0.05), (0.42, 0.02)]
    sh = tube("shaft", [(x, 0.05 * math.sin(3 * x + seed), 0) for x, _ in B], [r for _, r in B], bone, seg=24)
    kn = blob("knuckle", [((0.015, 0.052, 0.004), (0.074, 0.066, 0.072), (0, 0, 0.3)), ((0.015, -0.050, 0.0), (0.070, 0.062, 0.068), (0, 0, -0.3)),
                          ((0.075, 0, 0), (0.09, 0.070, 0.062), (0, 0, 0))], bone, 0.012, 6)
    kn.data.transform(Matrix.Translation((0, 0.05 * math.sin(seed), 0)))
    lump(kn, [(0.02, 8)], seed)
    subdiv(sh, 2); apply_mods(sh)
    return join([ob, sh, kn])


def thigh(mat, seed=0, s=1.0):
    r = random.Random(seed)
    e = [((0, 0, 0), (0.52 * s, 0.38 * s, 0.22 * s), (0, 0, 0)),
         ((0.26 * s, 0.10 * s, 0.03 * s), (0.36 * s, 0.32 * s, 0.21 * s), (0.2, 0, 0.5)),
         ((-0.30 * s, -0.06 * s, 0.0), (0.32 * s, 0.26 * s, 0.17 * s), (0, 0.25, -0.4)),
         ((0.05 * s, -0.20 * s, 0.05 * s), (0.42 * s, 0.17 * s, 0.13 * s), (0.4, 0, r.uniform(-0.3, 0.3)))]
    ob = blob("thigh", e, mat, 0.022, 10)
    lump(ob, [(0.10, 1.7), (0.035, 4.0), (0.012, 8), (0.005, 18)], seed + 20)
    return ob


def leaf(name, mat, L=0.8, W=0.28, curl=0.12, wave=0.02, seed=0, tip=1.0, n=44, m=17, thick=0.004):
    verts, faces, uvs = [], [], []
    for i in range(n):
        u = i / (n - 1)
        w = W * (math.sin(math.pi * u ** 0.85) ** 0.8) * (1 - 0.25 * u * tip) + 0.004
        for j in range(m):
            v = j / (m - 1) * 2 - 1
            z = curl * (abs(v) ** 1.6) * 0.5 + curl * 1.4 * (u - 0.5) ** 2 * 2 + wave * noise.noise(Vector((u * 5, v * 2, seed * 3.1))) * (0.4 + abs(v)) * 2
            verts.append((L * (u - 0.5), w * v * 0.5, z)); uvs.append((u, j / (m - 1)))
    for i in range(n - 1):
        for j in range(m - 1):
            a = i * m + j
            faces.append((a, a + m, a + m + 1, a + 1))
    ob = mesh_obj(name, verts, faces, mat)
    layer = ob.data.uv_layers.new(name="UVMap")
    for lp in ob.data.loops: layer.data[lp.index].uv = uvs[lp.vertex_index]
    s = ob.modifiers.new("solid", "SOLIDIFY"); s.thickness = thick
    return ob


def chili(mat, stem_mat, L=0.55, R=0.045, bend=0.18, seed=0):
    r = random.Random(seed)
    P = bez((0, 0, 0), (L * 0.35, bend * r.uniform(0.6, 1.2), 0.0), (L * 0.7, bend, 0.03), (L, bend * r.uniform(-0.3, 0.4), 0.02), 36)
    rad = [R * interp([0, 0.04, 0.2, 0.6, 0.9, 1.0], [0.55, 0.9, 1.0, 0.82, 0.36, 0.04], i / 35) * (1 + 0.05 * math.sin(i * 0.9 + seed)) for i in range(36)]
    ob = tube("chili", P, rad, mat, seg=24)
    ob.data.materials.append(stem_mat)
    st = tube("stem", bez((0.012, 0, 0), (-0.03, 0, 0), (-0.08, 0.01, 0.01), (-0.14, 0.03, 0.035), 10), [R * 0.72, R * 0.6, R * 0.34, *[R * 0.26] * 6, R * 0.32], stem_mat, seg=12)
    join([ob, st])
    return ob


def join(obs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    return obs[0]


def broth_mat(name, murk, tint, k=0.09):
    """Cloudy soup: what lies just under the surface shows through and fades with depth (attribute 'depth')."""
    M = Mat(name); p = M.pos()
    d = M.attr("depth").outputs["Fac"]
    fade = M.math("SUBTRACT", 1.0, M.math("EXPONENT", M.math("DIVIDE", d, -k)))
    n = M.noise(p, 2.4, 5, 0.6, 1.0)
    b = M.bump(M.noise(p, 4, 3), 0.012, 0.5)
    body_ = M.principled(base=M.mix(n, murk, tuple(min(1, c * 1.35) for c in murk)), rough=0.5, spec=0.0, sss=0.5, sss_r=(1, 0.7, 0.4), sss_s=0.12)
    see = M.n("BsdfTransparent", {"Color": tint})
    inner = M.n("MixShader", {0: fade, 1: see, 2: body_})
    gl = M.n("BsdfGlossy", {"Color": (1, 1, 1), "Roughness": 0.03, "Normal": b})
    return M.out(M.n("MixShader", {0: M.n("Fresnel", {"IOR": 1.34, "Normal": b}), 1: inner, 2: gl}))


def add_depth(pool, avoid, limit=0.6):
    """Store how far below each surface vertex the nearest food lies."""
    tree = bvh(avoid); out = []
    for v in pool.data.vertices:
        h = tree.ray_cast(v.co + Vector((0, 0, 0.02)), Vector((0, 0, -1)), limit)
        out.append(h[3] if h[0] is not None else limit)
    a = pool.data.attributes.new("depth", "FLOAT", "POINT"); a.data.foreach_set("value", out)


def pebble(name, mat, r=0.026, rough=0.12, seed=0, sub=3, squash=(1, 1, 1)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r)
    ob = bpy.context.active_object; ob.name = name
    for v in ob.data.vertices:
        v.co = Vector((v.co.x * squash[0], v.co.y * squash[1], v.co.z * squash[2])) * (1 + rough * noise.noise(v.co / r * 1.3 + Vector((seed * 5, 0, 0))))
    ob.data.materials.append(mat); ob.data.shade_smooth()
    return ob


def clove(mat, seed=0, s=1.0):
    P = bez((0, 0, 0), (0.07 * s, 0, 0.02 * s), (0.16 * s, 0, 0.02 * s), (0.25 * s, 0, -0.01), 22)
    rad = [0.066 * s * interp([0, 0.08, 0.35, 0.7, 0.92, 1], [0.35, 0.72, 1.0, 0.72, 0.28, 0.05], i / 21) for i in range(22)]
    return lump(tube("clove", P, rad, mat, seg=20, squash=0.8), [(0.014, 9)], seed)


def rice_mound(center, R=0.85, H=0.55, layers=3, density=1.0, seed=3, mat=None, power=2.0):
    """Boiled rice: individually placed 6.5 mm grains in overlapping layers over a soft dome."""
    rng = np.random.default_rng(seed)
    mat = mat or rice_mat()
    g = 15
    P = [(0.068 * (i / (g - 1) - 0.5), 0, 0.0022 * math.sin(math.pi * i / (g - 1))) for i in range(g)]
    grain = tube("grain", P, [0.0118 * math.sqrt(max(0.02, 1 - (2 * i / (g - 1) - 1) ** 2 * 0.985)) for i in range(g)], mat, seg=10)
    dome = lambda r: H * max(0.0, 1 - (r / R) ** power) ** 0.72
    X = []
    c = Vector(center)
    n = int(3300 * density * (R / 0.85) ** 2)
    for k in range(layers):
        depth = k * 0.021
        for _ in range(n):
            r = (R - depth * 0.5) * math.sqrt(rng.random()); a = rng.random() * 2 * math.pi
            x, y = r * math.cos(a), r * math.sin(a)
            wob = 0.05 * noise.noise(Vector((x * 3, y * 3, seed)))
            z = dome(r) + wob - depth + rng.normal(0, 0.008)
            e = 0.02
            nrm = Vector((-(dome(min(R, r + e)) - dome(max(0, r - e))) / (2 * e) * math.cos(a), -(dome(min(R, r + e)) - dome(max(0, r - e))) / (2 * e) * math.sin(a), 1)).normalized()
            if z < 0.0: z = 0.01 + rng.random() * 0.012
            q = nrm.to_track_quat("Z", "Y") @ Euler((rng.normal(0, 0.30), rng.normal(0, 0.34), rng.random() * 6.283)).to_quaternion()
            X.append((c + Vector((x, y, z)), q, rng.uniform(0.86, 1.10)))
    # stray grains at the foot of the mound
    for _ in range(int(34 * density)):
        r = R * rng.uniform(1.0, 1.16); a = rng.random() * 6.283
        X.append((c + Vector((r * math.cos(a), r * math.sin(a), 0.012)), Euler((0, 0, rng.random() * 6.283)).to_quaternion(), rng.uniform(0.85, 1.05)))
    ob = scatter("rice", grain, X)
    prof = [(R * f * 0.96, max(0.004, dome(R * f) - 0.055)) for f in np.linspace(1, 0.0, 20)]
    prof[-1] = (0.0, prof[-1][1])
    cr = lathe("rice_core", prof, mat, 48); cr.location = c
    return ob


def sauce_pool(name, mat, R, z, avoid=None, res=150, meniscus=0.035, reach=0.035, wobble=0.006, shape=None, seed=0):
    """Flat liquid surface in a round vessel that climbs slightly where it touches food and the vessel wall."""
    verts, faces, thin = [], [], []
    tree = bvh(avoid) if avoid else None
    nr, na = res, res * 3
    verts.append((0, 0, z)); thin.append(0.0)
    def height(x, y, r, Rm):
        h = z + wobble * noise.noise(Vector((x * 2.5, y * 2.5, seed)))
        t = 0.0
        if tree:
            _, _, _, d = tree.find_nearest(Vector((x, y, z)), 0.3)
            if d is not None: h += meniscus * math.exp(-d / reach); t = math.exp(-d / (reach * 0.8))
        h += meniscus * 0.7 * math.exp(-(Rm - r) / reach)
        t = max(t, math.exp(-(Rm - r) / (reach * 0.9)))
        return h, t * 0.8
    for i in range(1, nr + 1):
        for j in range(na):
            a = 2 * math.pi * j / na
            Rm = R * (shape(a) if shape else 1)
            r = Rm * (i / nr) ** 0.75
            x, y = r * math.cos(a), r * math.sin(a)
            h, t = height(x, y, r, Rm)
            verts.append((x, y, h)); thin.append(t)
    for j in range(na): faces.append((0, 1 + j, 1 + (j + 1) % na))
    for i in range(nr - 1):
        for j in range(na):
            a, b = 1 + i * na + j, 1 + i * na + (j + 1) % na
            faces.append((a, a + na, b + na, b))
    ob = mesh_obj(name, verts, faces, mat)
    at = ob.data.attributes.new("thin", "FLOAT", "POINT"); at.data.foreach_set("value", thin)
    return ob


def oil_drops(R, z, avoid, mat, n=60, rmin=0.012, rmax=0.055, seed=5):
    """Flat lenses of oil that float on the sauce without overlapping food or each other."""
    rng = random.Random(seed); tree = bvh(avoid); placed = []
    proto = lathe("lens", [(0, 0.16), (0.35, 0.145), (0.65, 0.10), (0.88, 0.045), (1.0, 0.0), (0.85, -0.05), (0.5, -0.09), (0, -0.11)], mat, 28)
    X = []
    for _ in range(n * 30):
        if len(X) >= n: break
        r = R * math.sqrt(rng.random()); a = rng.random() * 6.283; p = Vector((r * math.cos(a), r * math.sin(a), z))
        rad = rmin + (rmax - rmin) * rng.random() ** 2.6
        d = tree.find_nearest(p, 1.0)[3]
        if (d is not None and d < rad + 0.012) or R - r < rad + 0.03: continue
        if any((p - q).length < rad + s + 0.005 for q, s in placed): continue
        placed.append((p, rad)); X.append((p + Vector((0, 0, 0.001)), Quaternion(), rad))
    return scatter("oil", proto, X) if X else None


def import_model(name, scale=10.0):
    """CC0 glTF prop joined into one object, in kit units."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ASSETS, "models", name, name + ".gltf"))
    new = [o for o in bpy.data.objects if o not in before]
    ms = [o for o in new if o.type == "MESH"]
    ob = join(ms) if len(ms) > 1 else ms[0]
    ob.parent = None
    for o in new:
        if o != ob and o.name in bpy.data.objects: bpy.data.objects.remove(o)
    ob.scale = (scale,) * 3; ob.location = (0, 0, 0)
    bpy.context.view_layer.update()
    ob.data.transform(ob.matrix_world); ob.matrix_world = Matrix()
    zmin = min(v.co.z for v in ob.data.vertices)
    ob.data.transform(Matrix.Translation((0, 0, -zmin)))
    ob["size"] = max(max(v.co[i] for v in ob.data.vertices) - min(v.co[i] for v in ob.data.vertices) for i in range(3))
    return ob


def citrus_face():
    """Cut calamansi face: segments, membranes, pith and rind from polar coordinates."""
    M = Mat("citrus_face"); o = M.obj(); s = M.n("SeparateXYZ", {0: o})
    ang = M.math("ARCTAN2", s.outputs[1], s.outputs[0])
    r = M.n("VectorMath", {0: M.n("CombineXYZ", {0: s.outputs[0], 1: s.outputs[1]})}, operation="LENGTH").outputs["Value"]
    seg = M.math("ABSOLUTE", M.math("SINE", M.math("MULTIPLY", ang, 4.5)))
    memb = M.ramp(M.math("MULTIPLY", seg, r), [(0.006, 1.0), (0.020, 0.0)])
    pulp = M.mix(M.voronoi(M.scaled(o, (1, 1, 1)), 60), (0.90, 0.40, 0.03), (0.98, 0.62, 0.12))
    col = M.mix(memb, pulp, (0.93, 0.80, 0.50))
    col = M.mix(M.ramp(r, [(0.132, 0.0), (0.140, 1.0)]), col, (0.92, 0.86, 0.62))
    col = M.mix(M.ramp(r, [(0.150, 0.0), (0.156, 1.0)]), col, (0.12, 0.26, 0.02))
    b = M.bump(M.math("SUBTRACT", M.voronoi(o, 60), memb), 0.008, 0.7)
    return M.out(M.principled(base=col, rough=0.12, normal=b, sss=0.6, sss_r=(1, 0.5, 0.15), sss_s=0.06, coat=0.9, coat_rough=0.04))


def citrus_rind():
    M = Mat("citrus_rind"); o = M.obj()
    col = M.mix(M.ramp(M.noise(o, 5, 4), [(0.4, 0.0), (0.7, 1.0)]), (0.060, 0.19, 0.012), (0.26, 0.36, 0.03))
    pores = M.ramp(M.voronoi(o, 75), [(0.0, 0.0), (0.35, 1.0)])
    return M.out(M.principled(base=col, rough=0.28, normal=M.bump(pores, 0.004, 0.7), sss=0.25, sss_r=(0.5, 1, 0.2), sss_s=0.03, coat=0.5, coat_rough=0.12))


def calamansi(rind, face=None, seed=0, R=0.158):
    """Whole fruit, or a half with the cut face up when a face material is given (3.2 cm)."""
    n = 30
    if face:
        prof = [(0, -R * 0.94)] + [(R * math.cos(t), R * 0.94 * math.sin(t)) for t in np.linspace(-math.pi / 2 + 0.08, 0, n)]
        cup = lathe("cala", prof, rind, 56)
        disc = lathe("face", [(R * f, 0.004 * (1 - f) + 0.0015 * noise.noise(Vector((f * 9, seed, 0)))) for f in np.linspace(1, 0, 16)], face, 56)
        ob = join([cup, disc])
    else:
        ob = lathe("cala", [(0, -R * 0.94)] + [(R * math.cos(t), R * 0.94 * math.sin(t)) for t in np.linspace(-math.pi / 2 + 0.08, math.pi / 2 - 0.12, n * 2)] + [(0, R * 0.90)], rind, 56)
    return lump(ob, [(0.012, 6)], seed) if not face else ob


def banana_leaf(L=4.0, W=2.6, seed=0, height=None, nx=130, ny=70, mat=None, radius=None):
    """Cut piece of banana leaf. height(x, y) drapes it over what lies beneath; radius(angle) trims it round."""
    mat = mat or leaf_mat("banana", (0.022, 0.085, 0.008), (0.060, 0.170, 0.018), 0.34, (0.15, 0.27, 0.05), 46, 0.15)
    verts, faces, uvs, inside = [], [], [], []
    for i in range(nx):
        for j in range(ny):
            u, v = i / (nx - 1), j / (ny - 1)
            x, y = L * (u - 0.5), W * (v - 0.5)
            ok = True
            if radius:
                r, a = math.hypot(x, y), math.atan2(y, x); Rm = radius(a)
                if r > Rm: x, y, ok = x * Rm / r, y * Rm / r, False
            inside.append(ok)
            z = 0.035 * (0.5 + 0.5 * noise.noise(Vector((x * 1.1, y * 1.1, seed)))) + 0.005 * math.sin(x * 34 - abs(y) * 26)
            verts.append((x, y, z + (height(x, y) if height else 0.0) + 0.012)); uvs.append((x / L + 0.5, y / W + 0.5))
    for i in range(nx - 1):
        for j in range(ny - 1):
            a = i * ny + j; q = (a, a + ny, a + ny + 1, a + 1)
            if any(inside[k] for k in q): faces.append(q)
    ob = mesh_obj("banana_leaf", verts, faces, mat)
    layer = ob.data.uv_layers.new(name="UVMap")
    for lp in ob.data.loops: layer.data[lp.index].uv = uvs[lp.vertex_index]
    m = ob.modifiers.new("solid", "SOLIDIFY"); m.thickness = 0.006; m.offset = 1
    return ob


def enamel_plate(R=1.5, loc=(0, 0, 0), rim=(0.015, 0.05, 0.20)):
    """White enamelware with a coloured rim. Returns the object and its inner-surface height function."""
    k = R / 1.435
    inner = smooth_profile([(0, 0.045), (0.85 * k, 0.045), (1.02 * k, 0.07), (1.30 * k, 0.15), (1.42 * k, 0.172)], 10)
    prof = inner + smooth_profile([(1.435 * k, 0.160), (1.30 * k, 0.13), (1.02 * k, 0.03), (0.86 * k, 0.0), (0, 0.0)], 6)
    ob = lathe("plate", prof, ceramic("enamel", (0.80, 0.79, 0.74), rim=rim, rough=0.12, rim_r=R - 0.045), 160)
    ob.location = loc
    rs, zs = [p[0] for p in inner], [p[1] for p in inner]
    return ob, (lambda x, y: float(np.interp(math.hypot(x, y), rs, zs)))


def steam_volume(cache, frame, loc, scale=1.0, density=1.0, rot=0.0, color=(1, 1, 1), aniso=0.55, sequence=None):
    """Place a baked smoke frame (or sequence) as a volume object. sequence=(first_scene_frame, first_cache_frame, count)."""
    v = bpy.data.volumes.new("steam")
    v.filepath = os.path.join(cache, "data", f"fluid_data_{frame:04d}.vdb")
    if sequence:
        v.is_sequence = True; v.frame_start, off, v.frame_duration = sequence[0], sequence[1], sequence[2]; v.frame_offset = off - 1
    ob = link(bpy.data.objects.new("steam", v)); ob.location = loc; ob.scale = (scale,) * 3; ob.rotation_euler = (0, 0, rot)
    M = Mat("steam"); d = M.attr("density").outputs["Fac"]
    vol = M.n("VolumePrincipled", {"Color": color, "Density": M.math("MULTIPLY", d, density), "Anisotropy": aniso})
    vol.inputs["Density Attribute"].default_value = ""
    v.materials.append(M.out(volume=vol)); v.render.step_size = 0.0
    return ob


def bokeh_lights(n=16, y=(28, 46), x=(-22, 22), z=(-1, 11), strength=26, seed=2):
    """String-light bulbs far behind the food; the lens turns them into bokeh."""
    rng = random.Random(seed)
    for i in range(n):
        M = Mat("bulb"); c = rng.choice([(1.0, 0.50, 0.16), (1.0, 0.62, 0.28), (1.0, 0.36, 0.10), (0.95, 0.72, 0.45)])
        m = M.out(M.n("Emission", {"Color": c, "Strength": strength * rng.uniform(0.4, 1.3)}))
        b = pebble("bulb", m, rng.uniform(0.22, 0.5), 0.0, i, 2)
        b.location = (rng.uniform(*x), rng.uniform(*y), rng.uniform(*z)); b.visible_diffuse = b.visible_glossy = False


def record(objs, frames, faces=100, time_scale=1.0, key=None, **kw):
    """Simulate falling objects and bake every frame of their motion into keyframes."""
    s = bpy.context.scene; px = []
    for o in objs:
        q = centred_proxy(o, faces); px.append(body(q, **{**kw, **o.get("rb", {})}))
    w = s.rigidbody_world; w.time_scale = time_scale; s.frame_start, s.frame_end = 1, frames; w.point_cache.frame_end = frames
    path = os.path.join(CACHE, f"{key}.json") if key else None
    if path and os.path.exists(path): tracks = json.load(open(path))
    else:
        tracks = [[] for _ in objs]
        for f in range(1, frames + 1):
            s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
            for t, q in zip(tracks, px): t.append([list(r) for r in q.evaluated_get(dg).matrix_world])
        if path: os.makedirs(CACHE, exist_ok=True); json.dump(tracks, open(path, "w"))
    for ob in list(w.collection.objects): w.collection.objects.unlink(ob)
    bpy.ops.rigidbody.world_remove(); s.frame_set(1)
    for o, q, t in zip(objs, px, tracks):
        o.rotation_mode = "QUATERNION"; last = None
        for f, m in enumerate(t, 1):
            loc, rot, _ = (Matrix(m) @ Matrix.Translation(-Vector(q["c"]))).decompose()
            if last and rot.dot(last) < 0: rot.negate()
            last = rot; o.location, o.rotation_quaternion = loc, rot
            o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
        bpy.data.objects.remove(q)
    return tracks


def glide(ob, a, b, frames, attr="location"):
    """Constant-speed move with softened ends."""
    for f in range(1, frames + 1, 3):
        t = (f - 1) / (frames - 1); e = 0.7 * t + 0.3 * (t * t * (3 - 2 * t))
        setattr(ob, attr, Vector(a).lerp(Vector(b), e)); ob.keyframe_insert(attr, frame=f)
    setattr(ob, attr, b); ob.keyframe_insert(attr, frame=frames)


# ---------------------------------------------------------------- real-world surface
# Tableware, glass, set dressing and things that truly are glossy keep the finish they were given.
SMOOTH = ("cup_", "stoneware", "enamel", "celadon", "glass", "table", "board", "iron", "oil", "steam", "backdrop", "bulb", "spark", "eye",
          "flan", "milk", "yolk", "grate", "tray", "coal", "stick", "terracotta", "citrus_face", "caramel")
MEATY = ("pork", "belly", "bbq", "bstk", "tapa", "shred", "ground", "sis", "pk", "talong", "ham_face")
# Firm, moist flesh: tight surface and an even juicy sheen. Loose texture here reads as fluff.
FIRM = ("fish_", "daing", "ckn", "adobo_skin", "pork", "belly", "bbq", "bstk", "tapa", "shrimp", "ham_face", "shred")
SKIN = ("ckn", "adobo_skin")  # poultry skin: follicles and fine wrinkles, no fibre


def weather(amount=1.0):
    """Give every food surface the detail a close photograph shows: pores, fibres and blotches down to half a
    millimetre, darker crevices, and wetness in patches instead of an even clear coat."""
    for m in bpy.data.materials:
        if not m.use_nodes or m.name.startswith(SMOOTH) or m.get("weathered"): continue
        K = Mat.__new__(Mat); K.m, K.t = m, m.node_tree; m["weathered"] = 1
        src = lambda s: s.links[0].from_socket if s.links else (tuple(s.default_value) if hasattr(s.default_value, "__len__") else s.default_value)
        for b in [n for n in K.t.nodes if n.type == "BSDF_PRINCIPLED"]:
            i = b.inputs; sauce = bool(m.get("sauce")); meaty = m.name.startswith(MEATY); leaf_ = m.get("leaf"); saucy = bool(m.get("saucy")) or m.name.startswith(SKIN + ("bellpep", "bstk", "tapa", "gabi", "shrimp", "tom_", "tomato", "fish_silver", "turon_wrap", "smac", "mac", "mcore", "miki", "cherry", "grape", "peach", "pine", "nata"))
            rnd = K.n("ObjectInfo").outputs["Random"]
            o = K.n("VectorMath", {0: K.pos() if sauce else K.obj(), 1: K.n("CombineXYZ", {0: K.math("MULTIPLY", rnd, 0.0 if sauce else 13.0), 1: K.math("MULTIPLY", rnd, 0.0 if sauce else 7.0)})}, operation="ADD").outputs[0]
            fine, mid = K.noise(o, 44, 8, 0.70, 0.25), K.noise(o, 12, 7, 0.64, 0.7)
            span = lambda v, lo, hi, a=0.33, c=0.67: K.n("MapRange", {"Value": v, "From Min": a, "From Max": c, "To Min": 1 + (lo - 1) * amount, "To Max": 1 + (hi - 1) * amount}).outputs[0]
            tone = K.math("MULTIPLY", span(fine, 0.80, 1.14) if not sauce else span(fine, 0.94, 1.05), span(mid, 0.80, 1.12) if not sauce else span(mid, 0.80, 1.16))
            height = K.math("ADD", K.math("MULTIPLY", fine, 0.55), K.math("MULTIPLY", mid, 0.60))
            if meaty:
                fib = K.noise(K.scaled(o, (1.3, 10, 10)), 6.5, 8, 0.72, 0.5); tone = K.math("MULTIPLY", tone, span(fib, 0.66, 1.22)); height = K.math("ADD", height, K.math("MULTIPLY", fib, 1.1))
            if m.name.startswith(SKIN):
                pore = K.ramp(K.voronoi(o, 27), [(0.0, 1.0), (0.30, 0.0)]); wr = K.noise(K.scaled(o, (1.0, 3.2, 3.2)), 9, 6, 0.62, 1.2)
                height = K.math("ADD", K.math("MULTIPLY", pore, 0.40), K.math("ADD", K.math("MULTIPLY", wr, 0.75), K.math("MULTIPLY", fine, 0.25))); tone = K.math("MULTIPLY", span(mid, 0.62 if m.name.startswith("adobo") else 0.74, 1.24 if m.name.startswith("adobo") else 1.14), span(wr, 0.88, 1.08))
            if not sauce: tone = K.math("MULTIPLY", tone, span(K.n("NewGeometry").outputs["Pointiness"], 0.60, 1.14, 0.43, 0.56))
            base0 = src(i["Base Color"]); K.put(i["Base Color"], K.mix(1.0, base0, tone, "MULTIPLY"))
            if m.name.startswith("fish_silver"): height = K.math("MULTIPLY", height, 0.25)
            if m.name.startswith(("smac", "mac", "miki")):  # boiled pasta is smooth: only the dressing varies
                tone = span(mid, 0.93, 1.05); height = K.math("MULTIPLY", mid, 0.25); K.put(i["Base Color"], K.mix(1.0, base0, tone, "MULTIPLY"))
            wet = K.ramp(K.noise(o, 3.4, 5, 0.6, 0.8), [(0.47, 0.0), (0.60, 1.0)]); r0 = src(i["Roughness"])
            if m.get("firm") or m.name.startswith(FIRM):
                skin = m.name.startswith(SKIN); fish_ = m.name.startswith(("fish_", "daing"))
                tone = K.math("MULTIPLY", span(fine, 0.94, 1.05), span(mid, 0.84, 1.12)); tone = K.math("MULTIPLY", tone, span(K.n("NewGeometry").outputs["Pointiness"], 0.72, 1.10, 0.43, 0.56))
                K.put(i["Base Color"], K.mix(1.0, base0, tone, "MULTIPLY")); pore = K.ramp(K.voronoi(o, 27), [(0.0, 1.0), (0.26, 0.0)])
                h = K.math("ADD", K.math("MULTIPLY", fine, 0.22), K.math("MULTIPLY", pore if skin else mid, 0.45)); nor = K.bump(h, 0.0055, 0.8, src(i["Normal"]) if i["Normal"].links else None); K.put(i["Normal"], nor)
                r0 = src(i["Roughness"]); K.put(i["Roughness"], K.math("MAXIMUM", K.math("ADD", r0, K.math("MULTIPLY", K.math("SUBTRACT", mid, 0.42), 0.30)), 0.26))
                film = K.ramp(K.noise(o, 2.8, 4, 0.55, 0.5), [(0.36, 0.35), (0.62, 0.85)]); K.put(i["Coat Weight"], K.math("MULTIPLY", film, 0.75 if m.get("saucy") or skin else 0.60)); i["Coat Roughness"].default_value = 0.23
                K.put(i["Coat Normal"], K.bump(K.math("ADD", K.math("MULTIPLY", mid, 0.7), K.math("MULTIPLY", fine, 0.15)), 0.010, 0.7)); i["Specular IOR Level"].default_value = 0.48; continue
            if sauce:
                K.put(i["Roughness"], K.math("ADD", K.math("MULTIPLY", mid, 0.08), 0.075)); i["Coat Weight"].default_value = 0.0; i["Specular IOR Level"].default_value = 0.42
                nor = K.bump(mid, 0.0035, 0.5, src(i["Normal"]) if i["Normal"].links else None); K.put(i["Normal"], nor); continue
            dry = K.math("ADD", r0, K.math("ADD", 0.14 if leaf_ else 0.0 if saucy else 0.17, K.math("MULTIPLY", K.math("SUBTRACT", fine, 0.5), 0.45)), True)
            damp = K.math("ADD", r0, K.math("MULTIPLY", K.math("SUBTRACT", fine, 0.35), 0.35), True)
            K.put(i["Roughness"], K.math("MAXIMUM", K.n("MapRange", {"Value": wet, "To Min": dry, "To Max": damp}), 0.20))
            K.put(i["Coat Weight"], K.math("MULTIPLY", K.math("MULTIPLY", src(i["Coat Weight"]), wet if not saucy else K.math("ADD", K.math("MULTIPLY", wet, 0.5), 0.5)), 1.0 if saucy else 0.42)); i["Coat Roughness"].default_value = 0.17 if saucy else 0.22
            K.put(i["Subsurface Weight"], K.math("MULTIPLY", src(i["Subsurface Weight"]), 0.55)); i["Specular IOR Level"].default_value = 0.40
            nor = K.bump(height, (0.022 if meaty else 0.013) * amount, 0.9, src(i["Normal"]) if i["Normal"].links else None); K.put(i["Normal"], nor)
            # the film of sauce or broth on wet food fills the pores, so it is smoother than the surface beneath
            K.put(i["Coat Normal"], K.bump(mid, 0.012, 0.7) if saucy else nor)


# ---------------------------------------------------------------- knife-cut chunks and muscle
def cut(mat, r=(0.17, 0.15, 0.14), cuts=4, seed=0, keep=0.62, grain=0.0, rough=0.012):
    """A knife-cut chunk: starts as the whole round vegetable or muscle and loses flat slices, so one side stays
    curved like the outside and the rest are flat faces with real edges. grain > 0 adds muscle fibre along X."""
    rg = random.Random(seed * 13 + 5); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1.0); ob = bpy.context.active_object; ob.name = "cut"
    ob.data.materials.append(mat); ob.data.shade_smooth(); planes = []
    base = [Vector((0, 0, -1)), Vector((1, 0.1, 0.1)), Vector((-1, 0.2, 0)), Vector((0.1, 1, 0.1)), Vector((0, -1, 0.2)), Vector((0.1, 0, 1))]
    for b in base[:cuts]: planes.append(((b + Vector([rg.uniform(-0.28, 0.28) for _ in range(3)])).normalized(), rg.uniform(keep - 0.10, keep + 0.10)))
    outer = []
    for v in ob.data.vertices:
        c = v.co.copy(); hit = False
        for n, d in planes:
            k = c.dot(n) - d
            if k > 0: c -= n * k; hit = True
        outer.append(0.0 if hit else 1.0); v.co = Vector((c.x * r[0], c.y * r[1], c.z * r[2])) * rg.uniform(1, 1)
    s = rg.uniform(0.86, 1.14); ob.data.transform(Matrix.Scale(s, 4)); a = ob.data.attributes.new("outer", "FLOAT", "POINT"); a.data.foreach_set("value", outer)
    lump(ob, [(rough, 3.5), (rough * 0.7, 9), (0.004, 24), (0.0025, 48)], seed)
    if grain: lump(ob, [(grain, 12.0, (0.25, 2.2, 2.2)), (grain * 0.6, 22.0, (0.2, 2.2, 2.2))], seed + 3)
    return ob


def muscle(name, dark, mid, light, fat=0.25, sauce=None, samt=0.35):
    """Tender cooked meat: firm and dense. Fine tight grain along X that wanders a little, a few splits between the
    muscle bundles, soft marbling, and a juicy surface."""
    M = Mat(name); M.m["saucy"] = 1 if sauce else 0; M.m["firm"] = 1; rnd = M.n("ObjectInfo").outputs["Random"]
    o = M.n("VectorMath", {0: M.obj(), 1: M.n("CombineXYZ", {0: M.math("MULTIPLY", rnd, 9.0), 1: M.math("MULTIPLY", rnd, 21.0)})}, operation="ADD").outputs[0]
    bend = M.n("VectorMath", {0: M.n("TexNoise", {"Vector": o, "Scale": 1.7, "Detail": 2.0}).outputs[1], 1: (0.10, 0.10, 0.10)}, operation="MULTIPLY").outputs[0]; g = M.n("VectorMath", {0: o, 1: bend}, operation="ADD").outputs[0]
    grain = M.noise(M.scaled(g, (0.8, 17, 17)), 3.4, 5, 0.55, 0.15); broad = M.noise(o, 3.2, 4, 0.55, 0.6)
    split = M.ramp(M.math("ABSOLUTE", M.math("SUBTRACT", M.noise(M.scaled(g, (0.3, 3.4, 1.5)), 2.6, 3, 0.5, 0.4), 0.5)), [(0.0, 1.0), (0.016, 0.0)]); split = M.math("MULTIPLY", split, M.ramp(broad, [(0.48, 0.0), (0.62, 1.0)]))
    col = M.ramp(M.math("ADD", M.math("MULTIPLY", broad, 0.52), M.math("MULTIPLY", grain, 0.48)), [(0.36, dark), (0.52, mid), (0.70, light)])
    col = M.mix(M.math("MULTIPLY", split, 0.40), col, tuple(c * 0.5 for c in dark))
    marb = M.ramp(M.noise(M.scaled(g, (0.7, 3.4, 3.4)), 2.6, 5, 0.6, 1.0), [(0.62, 0.0), (0.68, 1.0)]); col = M.mix(M.math("MULTIPLY", marb, fat), col, (0.62, 0.42, 0.24))
    if sauce: col = M.mix(M.math("MULTIPLY", M.ramp(M.noise(o, 2.6, 4), [(0.42, 0.0), (0.64, 1.0)]), samt), col, sauce)
    b = M.bump(grain, 0.0125, 0.9); b = M.bump(M.math("SUBTRACT", 1.0, split), 0.010, 0.8, b); b = M.bump(broad, 0.020, 0.5, b)
    return M.out(M.principled(base=col, rough=0.36, normal=b, sss=0.12, sss_r=(1, 0.40, 0.22), sss_s=0.05, coat=0.75, coat_rough=0.24))
