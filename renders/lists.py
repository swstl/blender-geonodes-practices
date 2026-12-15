"""Skyline from a list: Field to List -> Sort List -> Filter List -> Mesh Line + Get List Item."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

reset()
camera((2, -19, 8.5), (0, 0, 2.4), lens=40)
ground(z=0)
obj = empty_mesh_object("Skyline")
t, gin, gout = gn(obj)

# 30 random heights as a list
ftl = node(t, "Field to List", {"Count": 30})
ftl.list_items.new("FLOAT", "Height")
rv = node(t, "Random Value", {"Min": 0.4, "Max": 6.0, "Seed": 11}, data_type="FLOAT")
t.links.new(rv.outputs[1] if rv.outputs[0].type != "VALUE" else rv.outputs[0], ftl.inputs[1])
heights = ftl.outputs[0]
idx = out(node(t, "Index"))
def item(lst, i=None):
    g = node(t, "Get List Item", {"List": lst, "Index": i if i is not None else idx})
    return g.outputs["Value"]
srt = node(t, "Sort List", {"List": heights, "Sort Weight": item(heights)})          # short -> tall
keep = node(t, "Filter List", {"List": srt.outputs[0], "Selection": node(t, "Compare", {"A": item(srt.outputs[0]), "B": 1.2}, data_type="FLOAT", operation="GREATER_THAN").outputs[0]})
flt = keep.outputs[0]
n = node(t, "List Length", {"List": flt}).outputs[0]
line = node(t, "Mesh Line", {"Count": n, "Offset": (0.55, 0, 0)})
h = item(flt)
cube = node(t, "Transform Geometry", {"Geometry": out(node(t, "Cube", {"Size": (0.4, 1.4, 1.0)})), "Translation": (0, 0, 0.5)})
inst = node(t, "Instance on Points", {"Points": out(line), "Instance": out(cube), "Scale": xyz(t, 1, 1, h)})
st = node(t, "Store Named Attribute", {"Geometry": out(inst), "Name": "h", "Value": fmath(t, "DIVIDE", h, 6.0)}, data_type="FLOAT", domain="INSTANCE")
mat = attr_material("Sky", "h", [(0.0, C["teal"]), (0.55, C["blue"]), (1.0, C["purple"])], roughness=0.35, attr_type="INSTANCER")
# center the skyline on x = 0
fin = node(t, "Transform Geometry", {"Geometry": set_material(t, out(st), mat), "Translation": xyz(t, x=fmath(t, "MULTIPLY", n, -0.275))})
finish(t, gout, out(fin))
render_still("lists")
