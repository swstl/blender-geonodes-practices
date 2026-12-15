"""Road along a curve, dashed center line, alternating lamps."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

reset()
camera((-3, -24, 16), (0, 0, 0), lens=32)
ground(color=(0.06, 0.12, 0.06))
obj = empty_mesh_object("Road")
t, gin, gout = gn(obj)
W = 2.0
line = node(t, "Curve Line", {"Start": (-22, 0, 0), "End": (22, 0, 0)})
rs = node(t, "Resample Curve", {"Curve": out(line), "Count": 150})
px = out(node(t, "Separate XYZ", {"Vector": out(node(t, "Position"))}), "X")
wig = fmath(t, "MULTIPLY", fmath(t, "SINE", fmath(t, "MULTIPLY", px, 0.28)), 5.0)
path = out(node(t, "Set Position", {"Geometry": out(rs), "Offset": xyz(t, y=wig)}))
prof = node(t, "Curve Line", {"Start": (-W, 0, 0), "End": (W, 0, 0)})
road = out(node(t, "Curve to Mesh", {"Curve": path, "Profile Curve": out(prof)}))
road = out(node(t, "Set Shade Smooth", {"Mesh": road, "Shade Smooth": True}))
road = set_material(t, road, material("Asphalt", (0.13, 0.13, 0.14), 0.9))

def yaw(tp):
    sx = node(t, "Separate XYZ", {"Vector": out(tp, "Tangent")})
    return xyz(t, z=fmath(t, "ARCTAN2", out(sx, "Y"), out(sx, "X")))
# dashes every 2 m
dp = node(t, "Curve to Points", {"Curve": path, "Length": 2.0}, mode="LENGTH")
dash = node(t, "Transform Geometry", {"Geometry": out(node(t, "Cube", {"Size": (1.0, 0.16, 0.03)}), "Mesh"), "Translation": (0, 0, 0.04)})
di = node(t, "Instance on Points", {"Points": out(dp, "Points"), "Instance": out(dash), "Rotation": yaw(dp)})
dashes = set_material(t, out(node(t, "Realize Instances", {"Geometry": out(di)})), material("Paint", C["white"], 0.6))

# lamps every 10 m, alternate sides
lp = node(t, "Curve to Points", {"Curve": path, "Length": 10.0}, mode="LENGTH")
pole = node(t, "Cylinder", {"Radius": 0.1, "Depth": 3.4}); pole = node(t, "Transform Geometry", {"Geometry": out(pole, "Mesh"), "Translation": (0, 0, 1.7)})
head = node(t, "Transform Geometry", {"Geometry": out(node(t, "Cube", {"Size": (0.6, 0.35, 0.18)}), "Mesh"), "Translation": (0, 0, 3.4)})
bulb = node(t, "Transform Geometry", {"Geometry": out(node(t, "Cube", {"Size": (0.5, 0.28, 0.05)}), "Mesh"), "Translation": (0, 0, 3.28)})
lamp = node(t, "Join Geometry")
t.links.new(set_material(t, out(pole), material("LampPole", C["grey"], 0.6)), lamp.inputs[0])
t.links.new(set_material(t, out(head), material("LampHead", C["grey"], 0.6)), lamp.inputs[0])
t.links.new(set_material(t, out(bulb), material("Bulb", C["yellow"], 0.3, emission=12.0)), lamp.inputs[0])
li = node(t, "Instance on Points", {"Points": out(lp, "Points"), "Instance": out(lamp), "Rotation": yaw(lp)})
side = fmath(t, "SUBTRACT", fmath(t, "MULTIPLY", fmath(t, "MODULO", out(node(t, "Index")), 2), 2.0), 1.0)
li = node(t, "Translate Instances", {"Instances": out(li), "Translation": xyz(t, y=fmath(t, "MULTIPLY", side, W + 0.6)), "Local Space": True})
j = node(t, "Join Geometry")
for g in (road, dashes, out(li)): t.links.new(g, j.inputs[0])
finish(t, gout, out(j))
render_still("road-curve")
