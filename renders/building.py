"""Building generator: subdivided box, inset windows, ledges, roof rim."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

reset()
camera((13, -14, 8.5), (0, 0, 3.0), lens=40)
ground()
obj = empty_mesh_object("Building")
t, gin, gout = gn(obj)
F, W, D = 6, 6, 4          # floors, width, depth (1 m cells)
cube = node(t, "Cube", {"Size": (W, D, F), "Vertices X": W + 1, "Vertices Y": D + 1, "Vertices Z": F + 1})
body = node(t, "Transform Geometry", {"Geometry": out(cube, "Mesh"), "Translation": (0, 0, F / 2)})
nz = out(node(t, "Separate XYZ", {"Vector": out(node(t, "Normal"))}), "Z")
side = out(node(t, "Compare", {"A": fmath(t, "ABSOLUTE", nz), "B": 0.1}, data_type="FLOAT", operation="LESS_THAN"))
roof = out(node(t, "Compare", {"A": nz, "B": 0.9}, data_type="FLOAT", operation="GREATER_THAN"))
# windows: individual extrude (separates the faces), inset with Scale Elements, push in
e1 = node(t, "Extrude Mesh", {"Mesh": out(body), "Selection": side, "Offset Scale": 0.0, "Individual": True})
sc = node(t, "Scale Elements", {"Geometry": out(e1, "Mesh"), "Selection": out(e1, "Top"), "Scale": 0.72})
e2 = node(t, "Extrude Mesh", {"Mesh": out(sc), "Selection": out(e1, "Top"), "Offset Scale": -0.12, "Individual": True})
win = out(e2, "Top")
lit = out(node(t, "Random Value", {"Probability": 0.45, "Seed": 3}, data_type="BOOLEAN"), "Value")
g = set_material(t, out(e2, "Mesh"), material("Wall", C["white"], 0.7))
g = set_material(t, g, material("WindowLit", C["yellow"], 0.3, emission=2.5), node(t, "Boolean Math", {0: win, 1: lit}, operation="AND").outputs[0])
g = set_material(t, g, material("WindowDark", C["blue"], 0.15, metallic=0.6), node(t, "Boolean Math", {0: win, 1: node(t, "Boolean Math", {0: lit}, operation="NOT").outputs[0]}, operation="AND").outputs[0])
# roof: raise a parapet, then sink the inner part
r1 = node(t, "Extrude Mesh", {"Mesh": g, "Selection": roof, "Offset Scale": 0.3})
r2 = node(t, "Scale Elements", {"Geometry": out(r1, "Mesh"), "Selection": out(r1, "Top"), "Scale": 0.88})
r3 = node(t, "Extrude Mesh", {"Mesh": out(r2), "Selection": out(r1, "Top"), "Offset Scale": -0.22})
g = set_material(t, out(r3, "Mesh"), material("Roof", C["grey"], 0.8), out(r3, "Top"))
# ledges between floors
line = node(t, "Mesh Line", {"Count": F - 1, "Offset": (0, 0, 1)})
pts = node(t, "Transform Geometry", {"Geometry": out(line), "Translation": (0, 0, 1)})
ledge = node(t, "Cube", {"Size": (W + 0.25, D + 0.25, 0.12)})
inst = node(t, "Instance on Points", {"Points": out(pts), "Instance": out(ledge, "Mesh")})
led = set_material(t, out(node(t, "Realize Instances", {"Geometry": out(inst)})), material("Ledge", C["grey"], 0.6))
j = node(t, "Join Geometry"); t.links.new(g, j.inputs[0]); t.links.new(led, j.inputs[0])
finish(t, gout, out(j))
render_still("building")
