"""Level a scan, scale it to a radius of 1 and photograph it straight down on a numbered grid, so pieces can be picked by coordinate.
args: scan_dir [key...]    Reads scan_dir/glb/KEY/model.glb and the turn for each key from sources.json;
saves scan_dir/flat/KEY.blend (one mesh) and scan_dir/flat/KEY.png."""
import json, math, os, sys, time, traceback
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
a = sys.argv[sys.argv.index("--") + 1:]; D = a[0]; os.makedirs(f"{D}/flat", exist_ok=True)
SOURCES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sources.json"), encoding="utf-8"))


def line(p, q, w, col):
    m = bpy.data.materials.get(col) or bpy.data.materials.new(col); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = {"g": (0, 0.9, 1, 1), "r": (1, 0, 0.6, 1)}[col]; o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0])
    d = (Vector(q) - Vector(p)).normalized() * w; n = Vector((-d.y, d.x, 0)); me = bpy.data.meshes.new("l"); me.from_pydata([Vector(p) + n, Vector(p) - n, Vector(q) - n, Vector(q) + n], [], [(0, 1, 2, 3)]); me.materials.append(m); bpy.context.scene.collection.objects.link(bpy.data.objects.new("l", me))


for k in a[1:] or SOURCES:
    rot = SOURCES[k].get("turn", ""); t = time.time(); first, _, rot = rot.partition("/") if "/" in rot else ("", "", rot)
    try:
        bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=f"{D}/glb/{k}/model.glb")
        me = [o for o in s.objects if o.type == "MESH" and len(o.data.polygons)]; bpy.ops.object.select_all(action="DESELECT")
        for o in me: o.data = o.data.copy() if o.data.users > 1 else o.data; o.select_set(True)
        bpy.context.view_layer.objects.active = me[0]
        if len(me) > 1: bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix(); o.name = k
        for x in list(s.objects):
            if x is not o: bpy.data.objects.remove(x)
        if rot and not rot.startswith("auto"): o.data.transform(Euler([math.radians(float(v)) for v in rot.split(",")]).to_matrix().to_4x4())
        if first: o.data.transform(Euler([math.radians(float(v)) for v in first.split(",")]).to_matrix().to_4x4())
        def fit():
            n = len(o.data.vertices); co = np.empty(n * 3, "f"); o.data.vertices.foreach_get("co", co); P = co.reshape(-1, 3); lo, hi = np.percentile(P, 1, 0), np.percentile(P, 99, 0); c = (lo + hi) / 2; r = max((hi - lo)[:2]) / 2
            o.data.transform(Matrix.Scale(1 / r, 4) @ Matrix.Translation(-Vector([float(v) for v in c])))
        fit()
        if rot.startswith("auto"):
            x, y, r = map(float, rot[5:].split(",")) if ":" in rot else (0, 0, 0.6)
            for _ in range(3):
                m = len(o.data.polygons); nn = np.empty(m * 3, "f"); cc = np.empty(m * 3, "f"); a = np.empty(m, "f"); o.data.polygons.foreach_get("normal", nn); o.data.polygons.foreach_get("center", cc); o.data.polygons.foreach_get("area", a); nn, cc = nn.reshape(-1, 3), cc.reshape(-1, 3)
                near = ((cc[:, 0] - x) ** 2 + (cc[:, 1] - y) ** 2 < r * r) & (nn[:, 2] > 0.1); v = Vector([float(q) for q in (nn[near] * a[near, None]).sum(0)]).normalized()
                o.data.transform(v.rotation_difference(Vector((0, 0, 1))).to_matrix().to_4x4()); fit()
        bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f"{D}/flat/{k}.blend", compress=False)
        for m in o.data.materials:  # show the photo itself, unlit
            if not m or not m.use_nodes: continue
            nt = m.node_tree; b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None); out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
            if b and out:
                e = nt.nodes.new("ShaderNodeEmission"); l = b.inputs["Base Color"].links or b.inputs["Emission Color"].links
                if l: nt.links.new(l[0].from_socket, e.inputs[0])
                else: e.inputs[0].default_value = b.inputs["Base Color"].default_value
                nt.links.new(e.outputs[0], out.inputs[0])
        zt = 3.0
        for i in range(-10, 11): w = 0.0035 if i % 5 == 0 else 0.0012; c = "r" if i % 5 == 0 else "g"; line((i / 10, -1.02, zt), (i / 10, 1.02, zt), w, c); line((-1.02, i / 10, zt), (1.02, i / 10, zt), w, c)
        cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s.collection.objects.link(cam); s.camera = cam; cam.location = (0, 0, 6); cam.data.type = "ORTHO"; cam.data.ortho_scale = 2.05
        s.render.engine = "CYCLES"; s.cycles.samples = 4; s.cycles.use_denoising = False; s.cycles.device = "CPU"; s.view_settings.view_transform = "Standard"; s.render.resolution_x = s.render.resolution_y = 820; s.render.film_transparent = False
        w = bpy.data.worlds.new("w"); s.world = w; s.render.filepath = f"{D}/flat/{k}.png"; bpy.ops.render.render(write_still=True)
        print("TOP", k, len(o.data.polygons), round(time.time() - t, 1), "s", flush=True)
    except Exception: print("TOPFAIL", k, traceback.format_exc()[-400:], flush=True)
