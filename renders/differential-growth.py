"""Differential growth: a closed curve smooths, repels itself and resamples -> wrinkly coral shape."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

N = 96
reset(frames=(1, N))
camera((0, 0, 14), (0, 0, 0), ortho=7.2)
bpy.data.objects["Sun"].rotation_euler = (math.radians(20), 0, math.radians(35))
obj = empty_mesh_object("Growth")
t, gin, gout = gn(obj)

circ = out(node(t, "Curve Circle", {"Radius": 0.6, "Resolution": 28}), "Curve")
si, so = zone(t, "Simulation")
link(t, circ, si.inputs["Geometry"])
frame = out(node(t, "Scene Time"), "Frame")

pos = out(node(t, "Position"))
idx = out(node(t, "Index"))
def at(i, v, dt="FLOAT_VECTOR"):
    return out(node(t, "Evaluate at Index", {"Index": i, "Value": v}, data_type=dt, domain="POINT"), "Value")
prev = out(node(t, "Offset Point in Curve", {"Point Index": idx, "Offset": -1}), "Point Index")
nxt = out(node(t, "Offset Point in Curve", {"Point Index": idx, "Offset": 1}), "Point Index")
avg = vmath(t, "SCALE", vmath(t, "ADD", at(prev, pos), at(nxt, pos)), scale=0.5)
smooth = vmath(t, "SUBTRACT", avg, pos)                      # pull to the neighbours' average
nn = out(node(t, "Index of Nearest"), "Index")
away = vmath(t, "SUBTRACT", pos, at(nn, pos))
d = vmath(t, "LENGTH", away)
push = vmath(t, "SCALE", vmath(t, "NORMALIZE", away), scale=fmath(t, "MAXIMUM", fmath(t, "SUBTRACT", 0.17, d), 0))  # push from close points
jit = out(node(t, "Random Value", {"Min": (-1, -1, 0), "Max": (1, 1, 0), "Seed": frame}, data_type="FLOAT_VECTOR"))
step = vmath(t, "ADD", vmath(t, "SCALE", smooth, scale=0.1), vmath(t, "SCALE", push, scale=0.25))
step = vmath(t, "ADD", step, vmath(t, "SCALE", jit, scale=0.006))
step = vmath(t, "ADD", step, vmath(t, "SCALE", vmath(t, "NORMALIZE", pos), scale=0.003))  # growth drive
step = vmath(t, "MULTIPLY", step, (1, 1, 0))
moved = node(t, "Set Position", {"Geometry": si.outputs["Geometry"], "Offset": step})
grown = node(t, "Resample Curve", {"Curve": out(moved), "Mode": "Length", "Length": fmath(t, "MAXIMUM", fmath(t, "SUBTRACT", 0.13, fmath(t, "MULTIPLY", frame, 0.0009)), 0.05)})
link(t, out(grown, "Curve"), so.inputs["Geometry"])

cur = so.outputs["Geometry"]
st = out(node(t, "Store Named Attribute", {"Geometry": cur, "Name": "r", "Value": vmath(t, "LENGTH", out(node(t, "Position")))}, data_type="FLOAT", domain="POINT"))
tube = node(t, "Curve to Mesh", {"Curve": st, "Profile Curve": out(node(t, "Curve Circle", {"Radius": 0.02, "Resolution": 8}), "Curve")})
mat = material("Coral", C["teal"], roughness=0.4, emission=0.6)
finish(t, gout, set_material(t, out(tube), mat))
for f in range(1, N + 1):
    bpy.context.scene.frame_set(f)
bpy.context.scene.frame_set(1)
render_anim("differential-growth")
