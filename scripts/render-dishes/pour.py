"""Bake the adobo sauce pour as a FLIP liquid. args: cache_dir resolution frames"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import adobo
a = sys.argv[sys.argv.index("--") + 1:]
cache, res, frames = a[0], int(a[1]), int(a[2])
s = reset(1); pieces, extras, bowl, pool = adobo.build()
keep = [proxy(p, 1600) for p in pieces] + [proxy(e, 200) for e in extras if e.name.startswith("bayleaf")]
lid = lathe("lid", [(0, adobo.SAUCE_Z - 0.035), (1.20, adobo.SAUCE_Z - 0.035), (1.20, -0.3), (0, -0.3)], None, 64); keep.append(lid)
# the real bowl is thinner than two grid cells, so liquid tunnels through it: collide with a thick-walled twin instead
inner = smooth_profile([(0, 0.075), (0.5, 0.075), (0.88, 0.14), (1.16, 0.36), (1.32, 0.69), (1.355, 0.72)], 8)
bw = lathe("thick", inner + [(1.75, 0.70), (1.75, -0.3), (0, -0.3)], None, 96); keep.append(bw)
for o in list(bpy.data.objects):
    if o not in keep: bpy.data.objects.remove(o)
s.frame_start, s.frame_end = 1, frames
bpy.ops.mesh.primitive_cube_add(size=1); dom = bpy.context.active_object; dom.name = "domain"
dom.scale = (2.8, 2.8, 2.5); dom.location = (0, 0, 1.45); bpy.ops.object.transform_apply(location=False, scale=True)
bpy.ops.object.modifier_add(type="FLUID"); dom.modifiers[0].fluid_type = "DOMAIN"; d = dom.modifiers[0].domain_settings
d.domain_type = "LIQUID"; d.resolution_max = res; d.cache_directory = cache; d.cache_type = "ALL"; d.cache_frame_start, d.cache_frame_end = 1, frames
d.time_scale = 0.42; d.use_mesh = True; d.mesh_scale = 2; d.mesh_particle_radius = 1.7; d.mesh_smoothen_pos = 3; d.mesh_smoothen_neg = 2; d.mesh_concave_upper = 3.0
d.particle_radius = 1.4; d.use_viscosity = len(a) > 3; d.viscosity_value = 0.02; d.cfl_condition = 3.0; d.timesteps_max = 6
for f in ("front", "back", "left", "right", "top", "bottom"): setattr(d, "use_collision_border_" + f, False)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.068, segments=24, ring_count=16); src = bpy.context.active_object; src.name = "spout"
bpy.ops.object.modifier_add(type="FLUID"); src.modifiers[0].fluid_type = "FLOW"; f = src.modifiers[0].flow_settings
f.flow_type = "LIQUID"; f.flow_behavior = "INFLOW"; f.use_initial_velocity = True; f.velocity_coord = (0, 0, -6.5); f.subframes = 2
for fr in range(1, frames + 1, 4):
    t = fr / frames; src.location = (0.14 + 0.26 * math.sin(t * 5.2), 0.02 - 0.20 * math.cos(t * 4.0), 2.50); src.keyframe_insert("location", frame=fr)
for fr, on in ((1, True), (43, True), (44, False)): f.use_inflow = on; f.keyframe_insert("use_inflow", frame=fr)
for o in keep:
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_add(type="FLUID"); m = o.modifiers[-1]; m.fluid_type = "EFFECTOR"
    m.effector_settings.effector_type = "COLLISION"; m.effector_settings.surface_distance = 0.4
    if o.name.startswith("bayleaf"): m.effector_settings.use_plane_init = True
bpy.context.view_layer.objects.active = dom; dom.select_set(True)
stage("setup"); bpy.ops.fluid.bake_all(); stage("baked")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(cache), os.path.basename(cache) + ".blend"))
for fr in (10, 30, 45, frames):
    s.frame_set(fr); vs = dom.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices
    out = sum(1 for v in vs if v.co.z + 1.45 < 0.66 and math.hypot(v.co.x, v.co.y) > 1.40)
    print("FRAME", fr, "verts", len(vs), "leaked outside bowl", out, flush=True)
