"""One building per face with a For Each Geometry Element zone."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

reset()
camera((17, -18, 14), (0, 0, 0.8), lens=38)
obj = empty_mesh_object("City")
t, gin, gout = gn(obj)
N = 7
grid = node(t, "Grid", {"Size X": 14, "Size Y": 14, "Vertices X": N + 1, "Vertices Y": N + 1})
# jitter the lot corners so lots have different areas (per-point random, shared vertices stay joined)
rj = node(t, "Random Value", {"Min": (-0.5, -0.5, 0), "Max": (0.5, 0.5, 0), "Seed": 11}, data_type="FLOAT_VECTOR")
lots = node(t, "Set Position", {"Geometry": out(grid), "Offset": out(rj, "Value")})

zi, zo = zone(t, "For Each Geometry Element")
zo.domain = "FACE"
zo.generation_items.new("GEOMETRY", "Building")
t.links.new(out(lots), zi.inputs["Geometry"])
idx = out(zi, "Index")
def rf(a, b, seed): return out(node(t, "Random Value", {"Min": a, "Max": b, "ID": idx, "Seed": seed}, data_type="FLOAT"), "Value")
inset = node(t, "Scale Elements", {"Geometry": out(zi, "Element"), "Scale": 0.62})
area = out(node(t, "Face Area"))
h = fmath(t, "ADD", rf(0.8, 3.2, 1), fmath(t, "MULTIPLY", area, 0.25))
e1 = node(t, "Extrude Mesh", {"Mesh": out(inset), "Offset Scale": h})
tower = out(node(t, "Random Value", {"Probability": 0.4, "ID": idx, "Seed": 2}, data_type="BOOLEAN"), "Value")
sel = out(node(t, "Boolean Math", {0: out(e1, "Top"), 1: tower}, operation="AND"))
s2 = node(t, "Scale Elements", {"Geometry": out(e1, "Mesh"), "Selection": sel, "Scale": 0.55})
e2 = node(t, "Extrude Mesh", {"Mesh": out(s2), "Selection": sel, "Offset Scale": rf(1.0, 2.5, 3)})
t.links.new(out(e2, "Mesh"), zo.inputs["Building"])
zo.inputs["Building"]  # connected

blds = out(zo, "Building")
pz = out(node(t, "Separate XYZ", {"Vector": out(node(t, "Position"))}), "Z")
st = node(t, "Store Named Attribute", {"Geometry": blds, "Name": "h", "Value": fmath(t, "DIVIDE", pz, 5.0)}, data_type="FLOAT", domain="POINT")
b = set_material(t, out(st), attr_material("Tower", "h", [(0, C["teal"]), (0.5, C["blue"]), (1.0, C["purple"])], roughness=0.4))
slab = node(t, "Extrude Mesh", {"Mesh": out(lots), "Offset Scale": -0.15})
base = set_material(t, out(slab, "Mesh"), material("Lot", (0.12, 0.125, 0.14), 0.8))
j = node(t, "Join Geometry"); t.links.new(b, j.inputs[0]); t.links.new(base, j.inputs[0])
finish(t, gout, out(j))
render_still("per-face-buildings")
