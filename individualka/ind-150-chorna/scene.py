import bpy, sys, math
from mathutils import Vector

VAR = sys.argv[sys.argv.index("--") + 1]   # "rifl" or "glad"
OUT = sys.argv[sys.argv.index("--") + 2]
SAMPLES = int(sys.argv[sys.argv.index("--") + 3]) if len(sys.argv) > sys.argv.index("--") + 3 else 160

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(name, col, rough, metal=0.0, spec=0.5, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    return m

def box(name, x0, x1, y0, y1, z0, z1, m, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    o = bpy.context.object; o.name = name; o.scale = (x1 - x0, y1 - y0, z1 - z0)
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        bv = o.modifiers.new("b", "BEVEL"); bv.width = bevel; bv.segments = 3
    o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    return o

M_BLACK = mat("black", (0.008, 0.008, 0.009), 0.55)
M_WHITE = mat("stone", (0.88, 0.88, 0.87), 0.12, coat=0.3)
M_GOLD = mat("gold", (0.95, 0.72, 0.38), 0.28, metal=1.0)
M_STEEL = mat("steel", (0.55, 0.55, 0.56), 0.3, metal=1.0)
M_DARK = mat("drain", (0.02, 0.02, 0.02), 0.4)

# wall: dark stone-like procedural (as in client photo), floor light
def stone_wall():
    m = bpy.data.materials.new("wall"); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 3.5; n1.inputs["Detail"].default_value = 12; n1.inputs["Distortion"].default_value = 0.8
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position = 0.42; e[0].color = (0.015, 0.02, 0.03, 1)
    e[1].position = 0.62; e[1].color = (0.10, 0.17, 0.22, 1)
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.18
    return m

def floor_mat():
    m = bpy.data.materials.new("floor"); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 3; n.inputs["Detail"].default_value = 6
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.42, 0.41, 0.4, 1); ramp.color_ramp.elements[1].color = (0.55, 0.54, 0.52, 1)
    nt.links.new(n.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.25
    return m

M_WALL = stone_wall(); M_FLOOR = floor_mat()
M_SIDE = mat("sidewall", (0.8, 0.79, 0.77), 0.7)

box("wall", -2.5, 2.5, 0.0, 0.05, 0, 2.7, M_WALL)
box("sidewall", 0.75, 0.80, -3.0, 0.0, 0, 2.7, M_SIDE)
box("floor", -2.5, 0.75, -3.5, 0.0, -0.02, 0.0, M_FLOOR)

# ---- countertop 1500 x 600 x 20 with integrated Boat bowl ----
TZ1, TZ0 = 0.85, 0.83
top = box("top", -0.75, 0.75, -0.60, 0.0, TZ0, TZ1, M_WHITE, bevel=0.002)
BY = -0.30            # bowl centre (depth)
body = box("bowlbody", -0.26, 0.26, BY - 0.1825, BY + 0.1825, TZ1 - 0.125, TZ0 + 0.001, M_WHITE)
cav = box("cav", -0.25, 0.25, BY - 0.1725, BY + 0.1725, TZ1 - 0.12, TZ1 + 0.05, M_WHITE)
bv = cav.modifiers.new("b", "BEVEL"); bv.width = 0.04; bv.segments = 8
bpy.context.view_layer.objects.active = cav; bpy.ops.object.modifier_apply(modifier="b")
for ob in (top, body):
    d = ob.modifiers.new("d", "BOOLEAN"); d.operation = "DIFFERENCE"; d.object = cav
    bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier="d")
cav.hide_render = True; cav.hide_viewport = True
print("DBG", len(top.data.vertices), len(body.data.vertices), [m.name for m in top.modifiers])
for ob in (top, body):
    for p in ob.data.polygons: p.use_smooth = False
bpy.ops.mesh.primitive_cylinder_add(radius=0.022, depth=0.004, location=(0.0, BY + 0.06, TZ1 - 0.118))
bpy.context.object.data.materials.append(M_DARK)
bpy.ops.mesh.primitive_torus_add(major_radius=0.024, minor_radius=0.004, location=(0.0, BY + 0.06, TZ1 - 0.117))
bpy.context.object.data.materials.append(M_STEEL)

# ---- wall mixer (brushed steel) ----
bpy.ops.mesh.primitive_cylinder_add(radius=0.028, depth=0.012, rotation=(math.pi / 2, 0, 0), location=(0, -0.006, 1.03))
bpy.context.object.data.materials.append(M_STEEL)
bpy.ops.mesh.primitive_cylinder_add(radius=0.011, depth=0.19, rotation=(math.pi / 2, 0, 0), location=(0, -0.095, 1.03))
bpy.context.object.data.materials.append(M_STEEL)
bpy.ops.mesh.primitive_cylinder_add(radius=0.011, depth=0.04, location=(0, -0.185, 1.012))
bpy.context.object.data.materials.append(M_STEEL)
bpy.ops.mesh.primitive_cylinder_add(radius=0.03, depth=0.06, rotation=(math.pi / 2, 0, 0), location=(0.17, -0.03, 1.03))
bpy.context.object.data.materials.append(M_STEEL)

# ---- wall-hung vanity 1500 x 500, 4 drawers ----
VZ0, VZ1 = 0.33, TZ0
car = box("carcass", -0.748, 0.748, -0.572, 0.0, VZ0, VZ1, M_BLACK)
cut = box("cut", -0.262, 0.262, BY - 0.185, BY + 0.185, TZ1 - 0.13, TZ1, M_BLACK)
d = car.modifiers.new("d", "BOOLEAN"); d.operation = "DIFFERENCE"; d.object = cut
bpy.context.view_layer.objects.active = car; bpy.ops.object.modifier_apply(modifier="d")
bpy.data.objects.remove(cut)
FT = 0.018; FY1 = -0.572; FY0 = FY1 - FT
g = 0.003
cols = [(-0.748, -g / 2), (g / 2, 0.748)]
rows = [(VZ0, (VZ0 + VZ1) / 2 - g / 2), ((VZ0 + VZ1) / 2 + g / 2, VZ1 - 0.002)]
for (x0, x1) in cols:
    for (z0, z1) in rows:
        if VAR == "rifl":
            box("fbase", x0, x1, FY0 + 0.006, FY1, z0, z1, M_BLACK, bevel=0.001)
            # ribs: pitch 20 mm, width 14 mm, 6 mm proud
            rib = box("rib", x0 + 0.004, x0 + 0.018, FY0, FY0 + 0.007, z0, z1, M_BLACK, bevel=0.0035)
            n = int((x1 - x0 - 0.008) / 0.02)
            a = rib.modifiers.new("a", "ARRAY"); a.count = n; a.use_relative_offset = False
            a.use_constant_offset = True; a.constant_offset_displace = (0.02, 0, 0)
            rib.modifiers.move(1, 0)
            # gold handle on the top edge, like the reference
            cx = (x0 + x1) / 2
            box("h", cx - 0.08, cx + 0.08, FY0 - 0.012, FY1 - 0.004, z1 - 0.004, z1 + 0.0015, M_GOLD, bevel=0.001)
            box("h2", cx - 0.08, cx + 0.08, FY0 - 0.012, FY0 - 0.009, z1 - 0.025, z1 + 0.0015, M_GOLD, bevel=0.0008)
        else:
            box("front", x0, x1, FY0, FY1, z0, z1, M_BLACK, bevel=0.0015)
            cx = (x0 + x1) / 2; hz = z1 - 0.055
            for sx in (-0.16, 0.16):
                bpy.ops.mesh.primitive_cylinder_add(radius=0.005, depth=0.03, rotation=(math.pi / 2, 0, 0), location=(cx + sx, FY0 - 0.015, hz))
                bpy.context.object.data.materials.append(M_GOLD)
            bpy.ops.mesh.primitive_cylinder_add(radius=0.006, depth=0.36, rotation=(0, math.pi / 2, 0), location=(cx, FY0 - 0.03, hz))
            bpy.context.object.data.materials.append(M_GOLD)

# ---- light & world ----
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.75, 0.75, 0.78, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.12
bpy.ops.object.light_add(type="AREA", location=(-1.2, -2.2, 2.3))
L = bpy.context.object; L.data.energy = 140; L.data.size = 1.6
L.rotation_euler = (Vector((0.1, -0.3, 0.7)) - L.location).to_track_quat("-Z", "Y").to_euler()
bpy.ops.object.light_add(type="AREA", location=(0.3, -0.6, 2.6))
L2 = bpy.context.object; L2.data.energy = 35; L2.data.size = 0.8
bpy.ops.object.light_add(type="AREA", location=(-2.4, -0.8, 1.2))
L3 = bpy.context.object; L3.data.energy = 30; L3.data.size = 1.5
L3.rotation_euler = (Vector((0, -0.3, 0.6)) - L3.location).to_track_quat("-Z", "Y").to_euler()

bpy.ops.object.camera_add(location=(-1.55, -2.45, 1.45))
cam = bpy.context.object; sc.camera = cam; cam.data.lens = 32
cam.rotation_euler = (Vector((0.08, -0.32, 0.66)) - cam.location).to_track_quat("-Z", "Y").to_euler()

sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.render.resolution_x = 1600; sc.render.resolution_y = 1200
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.filepath = OUT
import os
if os.environ.get("NORENDER"): raise SystemExit
bpy.ops.render.render(write_still=True)
