"""Bake a buoyant steam plume with Mantaflow. args: cache_dir resolution frames"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
a = sys.argv[sys.argv.index("--") + 1:]
cache, res, frames = a[0], int(a[1]), int(a[2])
s = reset(9); s.frame_start, s.frame_end = 1, frames
bpy.ops.mesh.primitive_cube_add(size=1); dom = bpy.context.active_object; dom.scale = (3.4, 3.4, 5.4); dom.location = (0, 0, 2.6)
bpy.ops.object.transform_apply(location=False, scale=True)
bpy.ops.object.modifier_add(type="FLUID"); dom.modifiers[0].fluid_type = "DOMAIN"
d = dom.modifiers[0].domain_settings
d.domain_type = "GAS"; d.resolution_max = res; d.cache_directory = cache; d.cache_type = "ALL"
d.cache_frame_start, d.cache_frame_end = 1, frames; d.cache_data_format = "OPENVDB"
d.use_adaptive_domain = False; d.vorticity = 0.22; d.alpha = 0.0; d.beta = 0.55
d.use_dissolve_smoke = True; d.dissolve_speed = 34; d.use_dissolve_smoke_log = True
for f in ("front", "back", "left", "right", "top", "bottom"): setattr(d, "use_collision_border_" + f, False)
tex = bpy.data.textures.new("puff", "CLOUDS"); tex.noise_scale = 0.42; tex.noise_depth = 2; tex.contrast = 2.6; tex.intensity = 0.80
src = lathe("src", [(0, 0.10), (0.95, 0.10), (0.95, 0.0), (0, 0.0)], None, 48); src.location = (0, 0, 0.02)
bpy.context.view_layer.objects.active = src
bpy.ops.object.modifier_add(type="FLUID"); src.modifiers[0].fluid_type = "FLOW"
f = src.modifiers[0].flow_settings
f.flow_type = "SMOKE"; f.flow_behavior = "INFLOW"; f.density = 1.0; f.temperature = 1.0; f.use_texture = True; f.noise_texture = tex; f.texture_size = 1.0
for fr in (1, frames):
    f.texture_offset = fr * 0.035; f.keyframe_insert("texture_offset", frame=fr)
bpy.ops.object.effector_add(type="TURBULENCE"); t = bpy.context.active_object.field; t.strength = 9; t.size = 1.1; t.noise = 1.0; t.flow = 0.3
bpy.context.view_layer.objects.active = dom; dom.select_set(True)
stage("setup"); bpy.ops.fluid.bake_all(); stage("baked")
import glob; fs = sorted(glob.glob(os.path.join(cache, "data", "*.vdb"))); print("FILES", len(fs), sum(map(os.path.getsize, fs)) // 1024, "KB", flush=True)
