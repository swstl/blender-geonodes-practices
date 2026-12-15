"""Point relaxation: clumped points (left) pushed apart by a Repeat zone (right)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

reset()
camera((0, -6, 24), (0, 0, 0), lens=36)
ground(z=-0.1)

obj = empty_mesh_object("Relax")
t, gin, gout = gn(obj)
H = 5.0
grid = node(t, "Grid", {"Size X": 2 * H, "Size Y": 2 * H, "Vertices X": 2, "Vertices Y": 2})
pts = out(node(t, "Distribute Points on Faces", {"Mesh": out(grid), "Density": 2.0, "Seed": 4}, distribute_method="RANDOM"), "Points")
p = out(node(t, "Position"))
# squash towards the center so the points clump
clump = vmath(t, "SCALE", vmath(t, "MULTIPLY", p, vmath(t, "ABSOLUTE", p)), scale=1 / H)
pts = out(node(t, "Set Position", {"Geometry": pts, "Position": clump}))

ri, ro = zone(t, "Repeat")
ri.inputs["Iterations"].default_value = 70
link(t, pts, ri.inputs[1])
# inside the loop: find nearest neighbour, push away if closer than R
R = 0.95
pos = out(node(t, "Position"))
nn = out(node(t, "Index of Nearest"))
other = out(node(t, "Evaluate at Index", {"Value": pos, "Index": nn}, data_type="FLOAT_VECTOR", domain="POINT"))
away = vmath(t, "SUBTRACT", pos, other)
dist = vmath(t, "LENGTH", away)
dirn = vmath(t, "NORMALIZE", away)
push = fmath(t, "MAXIMUM", fmath(t, "SUBTRACT", R, dist), 0.0)
step = vmath(t, "SCALE", dirn, scale=fmath(t, "MULTIPLY", push, 0.35))
newp = vmath(t, "ADD", pos, step)
newp = vmath(t, "MINIMUM", vmath(t, "MAXIMUM", newp, (-H, -H, 0)), (H, H, 0))
moved = out(node(t, "Set Position", {"Geometry": ri.outputs[1], "Position": newp}))
link(t, moved, ro.inputs[0])
after = ro.outputs[0]

def show(geo, dx, mat):
    geo = out(node(t, "Transform Geometry", {"Geometry": geo, "Translation": (dx, 0, 0)}))
    pos = out(node(t, "Position"))
    nn = out(node(t, "Index of Nearest"))
    other = out(node(t, "Evaluate at Index", {"Value": pos, "Index": nn}, data_type="FLOAT_VECTOR", domain="POINT"))
    d = vmath(t, "DISTANCE", pos, other)
    geo = out(node(t, "Store Named Attribute", {"Geometry": geo, "Name": "d", "Value": d}, data_type="FLOAT", domain="POINT"))
    ball = out(node(t, "UV Sphere", {"Radius": 0.13, "Segments": 16, "Rings": 8}), "Mesh")
    inst = out(node(t, "Instance on Points", {"Points": geo, "Instance": ball}))
    return set_material(t, inst, mat)

mat = attr_material("Dots", "d", [(0.0, C["orange"]), (0.5, C["yellow"]), (0.95, C["teal"])], roughness=0.4, attr_type="INSTANCER")
jn = node(t, "Join Geometry")
link(t, show(pts, -6.2, mat), jn.inputs[0])
link(t, show(after, 6.2, mat), jn.inputs[0])
for dx in (-6.2, 6.2):  # flat boards under each square
    b = out(node(t, "Grid", {"Size X": 2 * H + 0.6, "Size Y": 2 * H + 0.6, "Vertices X": 2, "Vertices Y": 2}))
    b = out(node(t, "Transform Geometry", {"Geometry": b, "Translation": (dx, 0, -0.02)}))
    link(t, set_material(t, b, material("Board", C["grey"], roughness=0.8)), jn.inputs[0])
finish(t, gout, out(jn))
render_still("relax-points")
