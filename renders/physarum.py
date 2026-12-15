"""Physarum: agents follow and deposit trails on a grid; a vein network emerges."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

reset(frames=(1, 72))
camera((0, -2, 17), (0, 0, 0), lens=31)
obj = empty_mesh_object("Slime")
t, gin, gout = gn(obj)
S = 5.0                      # half size of the world
STEPS, AGENTS, SPEED, SENS, PHI = 3, 12000, 0.09, 0.4, 0.6

na = lambda n: node(t, "Named Attribute", {"Name": n}).outputs["Attribute"]
store = lambda g, n, v, dom="POINT": node(t, "Store Named Attribute", {"Geometry": g, "Name": n, "Value": v}, data_type="FLOAT", domain=dom).outputs[0]
pos = out(node(t, "Position"))

# initial state
rp = node(t, "Random Value", {"Min": (-S, -S, 0), "Max": (S, S, 0), "Seed": 3}, data_type="FLOAT_VECTOR")
ra = node(t, "Random Value", {"Min": 0.0, "Max": 2 * math.pi, "Seed": 5}, data_type="FLOAT")
agents0 = store(node(t, "Points", {"Count": AGENTS, "Position": out(rp, "Value")}).outputs[0], "ang", out(ra, "Value"))
trail0 = store(out(node(t, "Grid", {"Size X": 2 * S, "Size Y": 2 * S, "Vertices X": 130, "Vertices Y": 130})), "trail", 0.0)

si, so = zone(t, "Simulation")
so.state_items.new("GEOMETRY", "Trail")
link(t, agents0, si.inputs["Geometry"]); link(t, trail0, si.inputs["Trail"])
ri, ro = zone(t, "Repeat")
ro.repeat_items.new("GEOMETRY", "Trail")
ri.inputs["Iterations"].default_value = STEPS
link(t, si.outputs["Geometry"], ri.inputs["Geometry"]); link(t, si.outputs["Trail"], ri.inputs["Trail"])
trail = ri.outputs["Trail"]

def samp(angle):
    d = xyz(t, fmath(t, "COSINE", angle), fmath(t, "SINE", angle))
    p = vmath(t, "ADD", pos, vmath(t, "SCALE", d, scale=SENS))
    idx = out(node(t, "Sample Nearest", {"Geometry": trail, "Sample Position": p}))
    return out(node(t, "Sample Index", {"Geometry": trail, "Value": na("trail"), "Index": idx}))

a = na("ang")
L, Cc, R = samp(fmath(t, "ADD", a, PHI)), samp(a), samp(fmath(t, "SUBTRACT", a, PHI))
steer = fmath(t, "MULTIPLY", fmath(t, "MINIMUM", fmath(t, "MAXIMUM", fmath(t, "MULTIPLY", fmath(t, "SUBTRACT", L, R), 1.5), -1.0), 1.0), 0.5)
keep = fmath(t, "GREATER_THAN", Cc, fmath(t, "MAXIMUM", L, R))
frame = out(node(t, "Scene Time"), "Frame")
seed = fmath(t, "ADD", fmath(t, "MULTIPLY", frame, 7.0), out(ri, "Iteration"))
noise = out(node(t, "Random Value", {"Min": -0.5, "Max": 0.5, "Seed": seed}, data_type="FLOAT"), "Value")
new_a = fmath(t, "ADD", fmath(t, "ADD", a, fmath(t, "MULTIPLY", steer, fmath(t, "SUBTRACT", 1.0, keep))), noise)
ag = store(ri.outputs["Geometry"], "ang", new_a)
ca, sa = fmath(t, "COSINE", na("ang")), fmath(t, "SINE", na("ang"))
moved = vmath(t, "ADD", pos, xyz(t, fmath(t, "MULTIPLY", ca, SPEED), fmath(t, "MULTIPLY", sa, SPEED)))
wr = node(t, "Vector Math", operation="WRAP")
set_input(t, wr, 0, moved); set_input(t, wr, 1, (S, S, 1.0)); set_input(t, wr, 2, (-S, -S, -1.0))
ag = node(t, "Set Position", {"Geometry": ag, "Position": wr.outputs[0]}).outputs[0]

# deposit where agents stand, then diffuse + decay
prox = node(t, "Geometry Proximity", {"Geometry": ag}, target_element="POINTS")
dep = fmath(t, "MULTIPLY", fmath(t, "MINIMUM", fmath(t, "MAXIMUM", fmath(t, "SUBTRACT", 1.0, fmath(t, "DIVIDE", out(prox, "Distance"), 0.075)), 0.0), 1.0), 0.25)
tr = store(trail, "tmp", fmath(t, "ADD", na("trail"), dep))
blur = node(t, "Blur Attribute", {"Value": na("tmp"), "Iterations": 1, "Weight": 1.0})
tr = store(tr, "trail", fmath(t, "MULTIPLY", out(blur), 0.9))
link(t, ag, ro.inputs["Geometry"]); link(t, tr, ro.inputs["Trail"])
link(t, ro.outputs["Geometry"], so.inputs["Geometry"]); link(t, ro.outputs["Trail"], so.inputs["Trail"])

res = so.outputs["Trail"]
res = node(t, "Set Position", {"Geometry": res, "Offset": xyz(t, z=fmath(t, "MULTIPLY", na("trail"), 0.12))}).outputs[0]
mat = attr_material("Slime", "trail", [(0.0, (0.01, 0.01, 0.02)), (0.2, C["purple"]), (1.0, C["orange"]), (2.5, C["yellow"])], roughness=0.6, emission=1.5)
finish(t, gout, set_material(t, res, mat))
render_anim("physarum", samples=16)
