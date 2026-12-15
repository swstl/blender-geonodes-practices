"""Fractal branching: a Repeat zone grows a 3D tree from one trunk."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

reset()
camera((15, -18, 9), (0, 0, 4.0), lens=62)
ground()

obj = empty_mesh_object("Tree")
t, gin, gout = gn(obj)

def attr(kind, name):
    return out(node(t, "Named Attribute", {"Name": name}, data_type=kind))

def store(geo, name, value, kind, domain="POINT"):
    return out(node(t, "Store Named Attribute", {"Geometry": geo, "Name": name, "Value": value}, data_type=kind, domain=domain))

# start: one point at the origin, pointing up, branch length 2
p0 = node(t, "Points", {"Count": 1})
g = store(out(p0), "rot", (0, 0, 0), "QUATERNION")
g = store(g, "len", 2.0, "FLOAT")
g = store(g, "dep", 0.0, "FLOAT")

ri, ro = zone(t, "Repeat")
ro.repeat_items.new("GEOMETRY", "Branches")
ri.inputs["Iterations"].default_value = 7
link(t, g, ri.inputs[1])
link(t, node(t, "Mesh Line", {"Count": 0}).outputs[0], ri.inputs[2])
T, B = ri.outputs[1], ri.outputs[2]

rot, ln, dep = attr("QUATERNION", "rot"), attr("FLOAT", "len"), attr("FLOAT", "dep")
cyl = node(t, "Cylinder", {"Radius": 1.0, "Depth": 1.0, "Vertices": 6})
cyl = out(node(t, "Transform Geometry", {"Geometry": out(cyl, "Mesh"), "Translation": (0, 0, 0.5)}))
w = fmath(t, "MULTIPLY", ln, 0.09)
inst = node(t, "Instance on Points", {"Points": T, "Instance": cyl, "Rotation": rot, "Scale": xyz(t, w, w, ln)})
inst = store(out(inst), "dep", dep, "FLOAT", "INSTANCE")
join = node(t, "Join Geometry")
link(t, B, join.inputs[0]); link(t, inst, join.inputs[0])

# branch ends, then 3 children per end
rv = node(t, "Rotate Vector", {"Vector": xyz(t, z=ln), "Rotation": rot})
ends = out(node(t, "Set Position", {"Geometry": T, "Offset": out(rv)}))
line = node(t, "Mesh Line", {"Count": 3, "Offset": (0, 0, 0)})
kids = out(node(t, "Mesh to Points", {"Mesh": out(line)}))
kids = store(kids, "az", fmath(t, "MULTIPLY", out(node(t, "Index")), 2.0944), "FLOAT")
kids = out(node(t, "Realize Instances", {"Geometry": out(node(t, "Instance on Points", {"Points": ends, "Instance": kids}))}))
def rnd(lo, hi, seed):
    return out(node(t, "Random Value", {"Min": lo, "Max": hi, "Seed": seed}, data_type="FLOAT"))
tilt = rnd(0.35, 0.7, 1)
az = fmath(t, "ADD", attr("FLOAT", "az"), rnd(-0.6, 0.6, 2))
loc = node(t, "Euler to Rotation", {"Euler": xyz(t, tilt, 0.0, az)})
newrot = node(t, "Rotate Rotation", {"Rotation": rot, "Rotate By": out(loc)}, rotation_space="LOCAL")
kids = store(kids, "rot", out(newrot), "QUATERNION")
kids = store(kids, "len", fmath(t, "MULTIPLY", ln, rnd(0.62, 0.8, 3)), "FLOAT")
kids = store(kids, "dep", fmath(t, "ADD", dep, 1.0), "FLOAT")
link(t, kids, ro.inputs[0])
link(t, out(join), ro.inputs[1])

res = ro.outputs[1]
mat = attr_material("Bark", "dep", [(0.0, C["brown"]), (3.0, C["orange"]), (6.0, C["yellow"])], roughness=0.6, attr_type="INSTANCER")
finish(t, gout, set_material(t, res, mat))
render_still("fractal-tree")
