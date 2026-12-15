"""One Mushroom group, three style bundles (cap color, cap size, stem height, spots)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

reset()
camera((0, -10.5, 2.8), (0, 0, 1.2), lens=40)
ground(z=0)
ITEMS = [("RGBA", "cap_color"), ("FLOAT", "cap_size"), ("FLOAT", "stem_height"), ("BOOLEAN", "spots")]

# ---- Mushroom group: one Bundle input
mg = bpy.data.node_groups.new("Mushroom", "GeometryNodeTree")
mg.interface.new_socket("Style", in_out="INPUT", socket_type="NodeSocketBundle")
mg.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
gi = mg.nodes.new("NodeGroupInput"); go = mg.nodes.new("NodeGroupOutput")
sep = node(mg, "Separate Bundle")
for ty, nm in ITEMS: sep.bundle_items.new(ty, nm)
mg.links.new(gi.outputs["Style"], sep.inputs[0])
col, size, height, spots = (sep.outputs[nm] for _, nm in ITEMS)

stem = node(mg, "Cylinder", {"Radius": 0.32, "Depth": 1.0, "Vertices": 24})
stem = node(mg, "Transform Geometry", {"Geometry": out(stem), "Translation": (0, 0, 0.5), "Scale": xyz(mg, 1, 1, height)})
stem_m = set_material(mg, out(stem), material("Stem", C["white"], 0.7))

sph = node(mg, "UV Sphere", {"Radius": 1.0, "Segments": 40, "Rings": 20})
z = out(node(mg, "Separate XYZ", {"Vector": out(node(mg, "Position"))}), "Z")
cap = node(mg, "Delete Geometry", {"Geometry": out(sph), "Selection": node(mg, "Compare", {"A": z, "B": -0.02}, data_type="FLOAT", operation="LESS_THAN").outputs[0]})
cap = node(mg, "Transform Geometry", {"Geometry": out(cap), "Scale": xyz(mg, size, size, fmath(mg, "MULTIPLY", size, 0.65))})
cap = node(mg, "Set Shade Smooth", {"Mesh": out(cap)})
capc = node(mg, "Store Named Attribute", {"Geometry": out(cap), "Name": "col", "Value": col}, data_type="FLOAT_COLOR", domain="POINT")
# spots: small flattened discs on the cap, only when 'spots' is true
d = node(mg, "Distribute Points on Faces", {"Mesh": out(capc), "Density": 5, "Seed": 2}, distribute_method="RANDOM")
dot = node(mg, "UV Sphere", {"Radius": 0.13, "Segments": 12, "Rings": 6})
dots = node(mg, "Instance on Points", {"Points": d.outputs["Points"], "Instance": out(dot), "Rotation": d.outputs["Rotation"],
                                      "Scale": xyz(mg, 1, 1, 0.5)})
dots = node(mg, "Realize Instances", {"Geometry": out(dots)})
dots_m = set_material(mg, out(dots), material("Spot", C["white"], 0.5))
dots_sw = node(mg, "Switch", {"Switch": spots, "True": dots_m}, input_type="GEOMETRY")
capm = set_material(mg, out(capc), color_attr_material("CapCol", "col", 0.35))
# lift cap onto the stem top
lift = node(mg, "Join Geometry"); [mg.links.new(s, lift.inputs[0]) for s in (capm, dots_sw.outputs[0])]
top = node(mg, "Transform Geometry", {"Geometry": out(lift), "Translation": xyz(mg, z=fmath(mg, "MULTIPLY", height, 0.97))})
allg = node(mg, "Join Geometry"); [mg.links.new(s, allg.inputs[0]) for s in (stem_m, out(top))]
mg.links.new(out(allg), go.inputs[0])

# ---- main tree: three style bundles
obj = empty_mesh_object("Mushrooms")
t, gin, gout = gn(obj)
styles = [((0.85, 0.12, 0.08, 1), 1.0, 1.0, True, -3.4), ((0.25, 0.12, 0.55, 1), 1.2, 0.8, False, 0.0), ((0.95, 0.62, 0.08, 1), 0.8, 1.7, True, 3.4)]
parts = []
for c, sz, h, sp, x in styles:
    cb = node(t, "Combine Bundle")
    for ty, nm in ITEMS: cb.bundle_items.new(ty, nm)
    for nm, v in zip(("cap_color", "cap_size", "stem_height", "spots"), (c, sz, h, sp)): cb.inputs[nm].default_value = v
    g = t.nodes.new("GeometryNodeGroup"); g.node_tree = mg
    t.links.new(cb.outputs[0], g.inputs["Style"])
    parts.append(node(t, "Transform Geometry", {"Geometry": g.outputs[0], "Translation": (x, 0, 0)}).outputs[0])
allj = node(t, "Join Geometry")
for p in parts: t.links.new(p, allj.inputs[0])
finish(t, gout, out(allj))
render_still("bundles")
