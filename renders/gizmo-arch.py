"""Stone arch: Arc -> Curve to Points -> boxes, plus two pillars. (Gizmos are viewport-only.)"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
reset(frames=(1, 1))
camera((7, -9, 4.2), (0, 0, 2.3), lens=40)
ground(40)
obj = empty_mesh_object("Arch")
t, gin, gout = gn(obj)
R, PH, N = 2.2, 1.6, 15
arc = node(t, "Arc", {"Radius": R, "Resolution": 64, "Sweep Angle": math.pi}, mode="RADIUS") if False else node(t, "Arc", {"Radius": R, "Resolution": 64, "Sweep Angle": math.pi, "Start Angle": 0})
pts = node(t, "Curve to Points", {"Curve": out(arc, "Curve"), "Count": N}, mode="COUNT")
stone = node(t, "Cube", {"Size": (2*math.pi*R/2/N*0.96, 0.7, 1.2)})
inst = node(t, "Instance on Points", {"Points": out(pts, "Points"), "Instance": out(stone), "Rotation": xyz(t, z=fmath(t, "ADD", fmath(t, "ARCTAN2", out(node(t,"Separate XYZ",{"Vector": out(node(t,"Position"))}),"Y"), out(node(t,"Separate XYZ",{"Vector": out(node(t,"Position"))}),"X")), math.pi/2))})
# stone colour alternates by index
idx = node(t, "Index")
alt = fmath(t, "MODULO", out(idx), 2)
inst2 = node(t, "Store Named Attribute", {"Geometry": out(inst), "Name": "a", "Value": alt}, data_type="FLOAT", domain="INSTANCE")
rot = node(t, "Transform Geometry", {"Geometry": out(inst2), "Rotation": (math.pi/2, 0, 0), "Translation": (0, 0, PH)})
pil = node(t, "Cube", {"Size": (0.7, 1.2, PH)})
pl = node(t, "Transform Geometry", {"Geometry": out(pil), "Translation": (R, 0, PH/2)})
pr = node(t, "Transform Geometry", {"Geometry": out(pil), "Translation": (-R, 0, PH/2)})
real = node(t, "Realize Instances", {"Geometry": out(rot)})
join = node(t, "Join Geometry")
for s in (out(real), out(pl), out(pr)): link(t, s, join.inputs[0])
mat = attr_material("Stone", "a", [(0, C["white"]), (1, C["grey"])], roughness=0.8)
finish(t, gout, set_material(t, out(join), mat))
render_still("gizmo-arch")
