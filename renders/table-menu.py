"""One table node group, three objects, each with another Leg Style from the Menu Switch."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

reset()
camera((0, -12.5, 6.0), (0, 0, 0.9), lens=36)
ground()
iface_sockets = {}
obj = empty_mesh_object("Table A")
t, gin, gout = gn(obj, "Table")
for name, default, lo, hi in (("Width", 2.6, 1.0, 6.0), ("Depth", 2.0, 1.0, 4.0), ("Height", 1.6, 0.6, 3.0)):
    s = t.interface.new_socket(name, in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value, s.min_value, s.max_value = default, lo, hi
t.interface.new_socket("Leg Style", in_out="INPUT", socket_type="NodeSocketMenu")
W, D, H = (out(gin, n) for n in ("Width", "Depth", "Height"))

ms = node(t, "Menu Switch", data_type="GEOMETRY")
items = ms.enum_definition.enum_items
items[0].name, items[1].name = "Square", "Round"  # a new Menu Switch comes with items A and B
items.new("Tapered")
t.links.new(out(gin, "Leg Style"), ms.inputs["Menu"])
LEG = 0.3
sq = node(t, "Transform Geometry", {"Geometry": out(node(t, "Cube", {"Size": xyz(t, LEG, LEG, H)}), "Mesh"), "Translation": xyz(t, z=fmath(t, "MULTIPLY", H, 0.5))})
rd = node(t, "Transform Geometry", {"Geometry": out(node(t, "Cylinder", {"Vertices": 24, "Radius": LEG / 2, "Depth": H}), "Mesh"), "Translation": xyz(t, z=fmath(t, "MULTIPLY", H, 0.5))})
tp = node(t, "Transform Geometry", {"Geometry": out(node(t, "Cone", {"Vertices": 4, "Radius Top": LEG * 0.8, "Radius Bottom": LEG * 0.22, "Depth": H}), "Mesh"), "Translation": xyz(t, z=fmath(t, "MULTIPLY", H, 0.5)), "Rotation": (0, 0, 0.7854)})
t.links.new(out(sq), ms.inputs["Square"]); t.links.new(out(rd), ms.inputs["Round"]); t.links.new(out(tp), ms.inputs["Tapered"])

# four corner points: a 2 x 2 grid
corners = node(t, "Grid", {"Size X": fmath(t, "SUBTRACT", W, 0.4), "Size Y": fmath(t, "SUBTRACT", D, 0.4), "Vertices X": 2, "Vertices Y": 2})
legs = node(t, "Instance on Points", {"Points": out(corners), "Instance": out(ms, "Output")})
legs = set_material(t, out(node(t, "Realize Instances", {"Geometry": out(legs)})), material("Legs", C["grey"], 0.5, metallic=0.3))
top = node(t, "Transform Geometry", {"Geometry": out(node(t, "Cube", {"Size": xyz(t, W, D, 0.14)}), "Mesh"), "Translation": xyz(t, z=H)})
top = set_material(t, out(top), material("Top", (0.55, 0.30, 0.12), 0.5))
j = node(t, "Join Geometry"); t.links.new(top, j.inputs[0]); t.links.new(legs, j.inputs[0])
finish(t, gout, out(j))

ids = {i.name: i.identifier for i in t.interface.items_tree if getattr(i, "in_out", "") == "INPUT"}
def setup(o, style, w, d, h, x):
    if not o.modifiers:
        o.modifiers.new("GeometryNodes", "NODES").node_group = t
    m = o.modifiers[0]
    inp = m.properties.inputs  # Blender 5.3: modifier values live in modifier.properties.inputs[identifier]
    inp[ids["Width"]], inp[ids["Depth"]], inp[ids["Height"]] = w, d, h
    inp[ids["Leg Style"]] = style
    o.location = (x, 0, 0)
setup(obj, 0, 2.6, 2.0, 1.6, -4.0)
for name, style, w, d, h, x in (("Table B", 1, 2.6, 2.0, 1.6, 0.0), ("Table C", 2, 2.6, 2.0, 1.6, 4.0)):
    setup(empty_mesh_object(name), style, w, d, h, x)
render_still("table-menu")
