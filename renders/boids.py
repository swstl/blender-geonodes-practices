"""Swarm: 200 agents seek a moving target, keep their distance (Index of Nearest) and point along their velocity."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

N, COUNT, VMAX = 96, 200, 6.0
reset(frames=(1, N))
bpy.context.scene.eevee.taa_render_samples = 24
camera((0, -22, 9), (0, 0, 2.0), lens=35)
ground(size=300, z=-1.0)

obj = empty_mesh_object("Swarm")
t, gin, gout = gn(obj)

def target_at(seconds):  # the moving target: a Lissajous loop in the air
    return xyz(t, fmath(t, "MULTIPLY", fmath(t, "COSINE", fmath(t, "MULTIPLY", seconds, 1.3)), 6.0),
               fmath(t, "MULTIPLY", fmath(t, "SINE", fmath(t, "MULTIPLY", seconds, 0.9)), 3.0),
               fmath(t, "ADD", 2.5, fmath(t, "MULTIPLY", fmath(t, "SINE", fmath(t, "MULTIPLY", seconds, 1.7)), 1.8)))

pts = node(t, "Points", {"Count": COUNT})
rv = node(t, "Random Value", {"Min": (-7, -3, 0.5), "Max": (7, 3, 5), "Seed": 2}, data_type="FLOAT_VECTOR")
start = node(t, "Set Position", {"Geometry": out(pts), "Position": out(rv)})
v0 = node(t, "Random Value", {"Min": (-1, -1, -1), "Max": (1, 1, 1), "Seed": 9}, data_type="FLOAT_VECTOR")
start = node(t, "Store Named Attribute", {"Geometry": out(start), "Name": "velocity", "Value": out(v0)}, data_type="FLOAT_VECTOR", domain="POINT")

si, so = zone(t, "Simulation")
link(t, out(start), si.inputs["Geometry"])
dt = out(si, "Delta Time")
pos = out(node(t, "Position"))
vel = out(node(t, "Named Attribute", {"Name": "velocity"}, data_type="FLOAT_VECTOR"), "Attribute")

# seek: velocity += (desired - velocity) * turn rate
secs = out(node(t, "Scene Time"), "Seconds")
tgt = target_at(secs)
desired = vmath(t, "SCALE", vmath(t, "NORMALIZE", vmath(t, "SUBTRACT", tgt, pos)), scale=VMAX)
steer = vmath(t, "SCALE", vmath(t, "SUBTRACT", desired, vel), scale=fmath(t, "MULTIPLY", dt, 1.6))

# separation: push away from the nearest neighbour when it is closer than R
R = 1.7
near = node(t, "Index of Nearest", {"Position": pos})
npos = out(node(t, "Evaluate at Index", {"Value": pos, "Index": out(near, "Index")}, data_type="FLOAT_VECTOR", domain="POINT"), "Value")
away = vmath(t, "SUBTRACT", pos, npos)
dist = out(node(t, "Vector Math", {0: away}, operation="LENGTH"), "Value")
push = fmath(t, "MULTIPLY", fmath(t, "MAXIMUM", fmath(t, "SUBTRACT", 1.0, fmath(t, "DIVIDE", dist, R)), 0.0), 40.0)
push = fmath(t, "MULTIPLY", push, out(near, "Has Neighbor"))
sep = vmath(t, "SCALE", vmath(t, "NORMALIZE", away), scale=fmath(t, "MULTIPLY", push, dt))

v1 = vmath(t, "ADD", vmath(t, "ADD", vel, steer), sep)
# clamp the speed
ln = out(node(t, "Vector Math", {0: v1}, operation="LENGTH"), "Value")
v2 = vmath(t, "SCALE", v1, scale=fmath(t, "DIVIDE", fmath(t, "MINIMUM", ln, VMAX), fmath(t, "MAXIMUM", ln, 0.001)))
g = node(t, "Store Named Attribute", {"Geometry": out(si, "Geometry"), "Name": "velocity", "Value": v2}, data_type="FLOAT_VECTOR", domain="POINT")
vel_b = out(node(t, "Named Attribute", {"Name": "velocity"}, data_type="FLOAT_VECTOR"), "Attribute")
g = node(t, "Set Position", {"Geometry": out(g), "Offset": vmath(t, "SCALE", vel_b, scale=dt)})
link(t, out(g), so.inputs["Geometry"])

# cones pointing along the velocity
velo = out(node(t, "Named Attribute", {"Name": "velocity"}, data_type="FLOAT_VECTOR"), "Attribute")
rot = out(node(t, "Align Rotation to Vector", {"Vector": velo}, axis="Z"), "Rotation")
cone = node(t, "Cone", {"Radius Bottom": 0.28, "Depth": 1.0, "Vertices": 12})
cone = node(t, "Set Shade Smooth", {"Mesh": out(cone, "Mesh")})
inst = node(t, "Instance on Points", {"Points": out(so, "Geometry"), "Instance": out(cone), "Rotation": rot})
inst = node(t, "Store Named Attribute", {"Geometry": out(inst), "Name": "c", "Value": out(node(t, "Random Value", {"Min": 0.0, "Max": 1.0, "Seed": 4}))}, data_type="FLOAT", domain="INSTANCE")
mat = attr_material("Agents", "c", [(0.0, C["teal"]), (0.5, C["blue"]), (1.0, C["purple"])], roughness=0.35, attr_type="INSTANCER")
fish = set_material(t, out(inst), mat)

# the target: a glowing ball
ball = node(t, "UV Sphere", {"Radius": 0.3})
ball = node(t, "Transform Geometry", {"Geometry": out(ball, "Mesh"), "Translation": tgt})
ball = set_material(t, out(ball), material("Target", C["orange"], emission=3.0))
fin = node(t, "Join Geometry")
link(t, fish, fin.inputs[0])
link(t, ball, fin.inputs[0])
finish(t, gout, out(fin))

sc = bpy.context.scene
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f)
sc.frame_set(sc.frame_start)
render_anim("boids")
