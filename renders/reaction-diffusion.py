"""Gray-Scott reaction-diffusion on a grid, pushed out into relief."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

N = 72
reset(frames=(1, 60))
camera((8, -9, 11), (0, 0, 0), lens=45)
ground(60, z=-0.4)
obj = empty_mesh_object("Coral")
t, gin, gout = gn(obj)

grid = node(t, "Grid", {"Size X": 10, "Size Y": 10, "Vertices X": 112, "Vertices Y": 112})
na = lambda n: node(t, "Named Attribute", {"Name": n}).outputs["Attribute"]
store = lambda g, n, v: node(t, "Store Named Attribute", {"Geometry": g, "Name": n, "Value": v}, data_type="FLOAT", domain="POINT").outputs[0]
# seed: A = 1 everywhere, B = 1 in random spots
rnd = node(t, "Random Value", {"Probability": 0.03}, data_type="BOOLEAN")
g0 = store(out(grid), "A", 1.0)
g0 = store(g0, "B", fmath(t, "MULTIPLY", out(rnd, "Value"), 1.0))
# a little clump in the middle so the pattern starts in a known place
si, so = zone(t, "Simulation")
link(t, g0, si.inputs["Geometry"])
ri, ro = zone(t, "Repeat")
ri.inputs["Iterations"].default_value = STEPS = 24
link(t, si.outputs["Geometry"], ri.inputs["Geometry"])

# one step (reads old A,B; writes temp A2,B2; then copies)
A, B = na("A"), na("B")
def lap(name, v):
    b = node(t, "Blur Attribute", {"Value": v, "Iterations": 1, "Weight": 1.0})
    return fmath(t, "SUBTRACT", out(b), v)
lA, lB = lap("A", A), lap("B", B)
abb = fmath(t, "MULTIPLY", A, fmath(t, "MULTIPLY", B, B))
f, k = 0.055, 0.062
newA = fmath(t, "ADD", fmath(t, "ADD", A, fmath(t, "MULTIPLY", lA, 0.45)), fmath(t, "SUBTRACT", fmath(t, "MULTIPLY", fmath(t, "SUBTRACT", 1.0, A), f), abb))
newB = fmath(t, "ADD", fmath(t, "ADD", B, fmath(t, "MULTIPLY", lB, 0.22)), fmath(t, "SUBTRACT", abb, fmath(t, "MULTIPLY", B, k + f)))
g = ri.outputs["Geometry"]
g = store(g, "A2", fmath(t, "MINIMUM", fmath(t, "MAXIMUM", newA, 0.0), 1.0))
g = store(g, "B2", fmath(t, "MINIMUM", fmath(t, "MAXIMUM", newB, 0.0), 1.0))
g = store(g, "A", na("A2"))
g = store(g, "B", na("B2"))
link(t, g, ro.inputs["Geometry"])
link(t, ro.outputs["Geometry"], so.inputs["Geometry"])

# relief: push vertices up by B along Z, smoothed shading
res = so.outputs["Geometry"]
res = node(t, "Set Position", {"Geometry": res, "Offset": xyz(t, z=fmath(t, "MULTIPLY", na("B"), 0.9))}).outputs[0]
res = node(t, "Set Shade Smooth", {"Mesh": res}).outputs[0]
mat = attr_material("Coral", "B", [(0.0, C["purple"]), (0.35, C["teal"]), (0.7, C["orange"]), (1.0, C["yellow"])], roughness=0.45)
finish(t, gout, set_material(t, res, mat))
render_anim("reaction-diffusion", samples=24)
