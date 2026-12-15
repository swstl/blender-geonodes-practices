"""Hydraulic erosion: droplets run downhill on a noise heightfield, erode and deposit."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

ITERS = int(os.environ.get("ITERS", 450))
DROPS, CELL, LIFE = 8000, 10 / 139, 30
S = 5.0
reset(frames=(1, 1))
camera((8.5, -9.5, 8.5), (0, 0.3, 0.0), lens=38)
obj = empty_mesh_object("Terrain")
t, gin, gout = gn(obj)
na = lambda n, dt="FLOAT": node(t, "Named Attribute", {"Name": n}, data_type=dt).outputs["Attribute"]
store = lambda g, n, v, dt="FLOAT": node(t, "Store Named Attribute", {"Geometry": g, "Name": n, "Value": v}, data_type=dt, domain="POINT").outputs[0]
pos = out(node(t, "Position"))
vec = lambda x, y, z=0.0: xyz(t, x, y, z)
vx = lambda v, i: out(node(t, "Separate XYZ", {"Vector": v}), "XYZ"[i])

# start terrain
nz = node(t, "Noise Texture", {"Vector": pos, "Scale": 0.35, "Detail": 5.0, "Roughness": 0.5}, noise_dimensions="3D")
h0 = fmath(t, "MULTIPLY", fmath(t, "SUBTRACT", out(nz, "Factor"), 0.5), 6.0)
terr0 = store(out(node(t, "Grid", {"Size X": 2 * S, "Size Y": 2 * S, "Vertices X": 140, "Vertices Y": 140})), "h", h0)
rp = node(t, "Random Value", {"Min": (-S, -S, 0), "Max": (S, S, 0), "Seed": 11}, data_type="FLOAT_VECTOR")
dr = node(t, "Points", {"Count": DROPS, "Position": out(rp, "Value")}).outputs[0]
for n in ("sed", "d"):
    dr = store(dr, n, 0.0)
dr = store(dr, "water", 1.0)
dr = store(dr, "vel", (0, 0, 0), "FLOAT_VECTOR")

ri, ro = zone(t, "Repeat")
ro.repeat_items.new("GEOMETRY", "Terrain")
ri.inputs["Iterations"].default_value = ITERS
link(t, dr, ri.inputs["Geometry"]); link(t, terr0, ri.inputs["Terrain"])
terr = ri.outputs["Terrain"]

def height(p):
    idx = out(node(t, "Sample Nearest", {"Geometry": terr, "Sample Position": p}))
    return out(node(t, "Sample Index", {"Geometry": terr, "Value": na("h"), "Index": idx}))

E_ = 2 * CELL
hc = height(pos)
gx = fmath(t, "SUBTRACT", height(vmath(t, "ADD", pos, vec(E_, 0))), height(vmath(t, "SUBTRACT", pos, vec(E_, 0))))
gy = fmath(t, "SUBTRACT", height(vmath(t, "ADD", pos, vec(0, E_))), height(vmath(t, "SUBTRACT", pos, vec(0, E_))))
grad = vmath(t, "SCALE", vec(gx, gy), scale=1 / (2 * E_))
vel = vmath(t, "SUBTRACT", vmath(t, "SCALE", na("vel", "FLOAT_VECTOR"), scale=0.4), vmath(t, "SCALE", grad, scale=0.35))
step = vmath(t, "SCALE", vmath(t, "NORMALIZE", vel), scale=CELL)
newp = vmath(t, "ADD", pos, step)
dh = fmath(t, "SUBTRACT", height(newp), hc)
speed = vmath(t, "LENGTH", vel)
slope = fmath(t, "MAXIMUM", fmath(t, "DIVIDE", fmath(t, "MULTIPLY", dh, -1.0), CELL), 0.03)
cap = fmath(t, "MULTIPLY", fmath(t, "MULTIPLY", slope, fmath(t, "MINIMUM", speed, 3.0)), fmath(t, "MULTIPLY", na("water"), 0.6))
dterr = fmath(t, "MINIMUM", fmath(t, "MAXIMUM", fmath(t, "MULTIPLY", fmath(t, "SUBTRACT", na("sed"), cap), 0.2), -0.006), 0.003)

# respawn every LIFE steps, staggered by index
age = fmath(t, "MODULO", fmath(t, "ADD", out(ri, "Iteration"), out(node(t, "Index"))), LIFE)
fresh = fmath(t, "LESS_THAN", age, 0.5)
keep = fmath(t, "SUBTRACT", 1.0, fresh)
seed = out(ri, "Iteration")
rnd = node(t, "Random Value", {"Min": (-S, -S, 0), "Max": (S, S, 0), "Seed": seed}, data_type="FLOAT_VECTOR")
wr = node(t, "Vector Math", operation="WRAP")
set_input(t, wr, 0, newp); set_input(t, wr, 1, (S, S, 1.0)); set_input(t, wr, 2, (-S, -S, -1.0))
newpos = vmath(t, "ADD", vmath(t, "SCALE", wr.outputs[0], scale=keep), vmath(t, "SCALE", out(rnd, "Value"), scale=fresh))
g = ri.outputs["Geometry"]
g = store(g, "d", fmath(t, "MULTIPLY", dterr, keep))
g = store(g, "sed", fmath(t, "MULTIPLY", fmath(t, "SUBTRACT", na("sed"), dterr), keep))
g = store(g, "water", fmath(t, "ADD", fmath(t, "MULTIPLY", fmath(t, "MULTIPLY", na("water"), 0.985), keep), fresh))
g = store(g, "vel", vmath(t, "SCALE", vel, scale=keep), "FLOAT_VECTOR")
g = node(t, "Set Position", {"Geometry": g, "Position": newpos}).outputs[0]

# write back: each terrain vertex takes the change of its nearest droplet, blurred
near = out(node(t, "Sample Nearest", {"Geometry": g}))
dval = out(node(t, "Sample Index", {"Geometry": g, "Value": na("d"), "Index": near}))
prox = out(node(t, "Geometry Proximity", {"Geometry": g}, target_element="POINTS"), "Distance")
brush = fmath(t, "MINIMUM", fmath(t, "MAXIMUM", fmath(t, "SUBTRACT", 1.0, fmath(t, "DIVIDE", prox, 1.7 * CELL)), 0.0), 1.0)
tr = store(terr, "dd", fmath(t, "MULTIPLY", dval, brush))
bl = node(t, "Blur Attribute", {"Value": na("dd"), "Iterations": 3, "Weight": 1.0})
tr = store(tr, "h", fmath(t, "ADD", na("h"), out(bl)))
link(t, g, ro.inputs["Geometry"]); link(t, tr, ro.inputs["Terrain"])

res = ro.outputs["Terrain"]
res = node(t, "Set Position", {"Geometry": res, "Offset": xyz(t, z=na("h"))}).outputs[0]
res = node(t, "Set Shade Smooth", {"Mesh": res}).outputs[0]
mat = attr_material("Rock", "h", [(-1.2, C["green"]), (-0.2, C["brown"]), (0.6, C["grey"]), (1.4, C["white"])], roughness=0.85)
finish(t, gout, set_material(t, res, mat))
render_still("erosion")
