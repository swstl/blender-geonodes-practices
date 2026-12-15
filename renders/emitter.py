"""Particle fountain: a Simulation Zone spawns points every frame, ages them and deletes the old ones."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

N, LIFE = 96, 2.0
reset(frames=(1, N))
camera((0, -13, 3.6), (0, 0, 3.0), lens=42)
ground(size=300)

obj = empty_mesh_object("Fountain")
t, gin, gout = gn(obj)
si, so = zone(t, "Simulation")
link(t, gin.outputs[0], si.inputs["Geometry"])  # start: the input (empty mesh)
dt = out(si, "Delta Time")

# existing particles: gravity, move, age
def attr(name, vec=False):
    return out(node(t, "Named Attribute", {"Name": name}, data_type="FLOAT_VECTOR" if vec else "FLOAT"), "Attribute")

v1 = vmath(t, "ADD", attr("velocity", True), vmath(t, "SCALE", (0, 0, -9.81), scale=dt))
g = node(t, "Store Named Attribute", {"Geometry": out(si, "Geometry"), "Name": "velocity", "Value": v1}, data_type="FLOAT_VECTOR", domain="POINT")
g = node(t, "Set Position", {"Geometry": out(g), "Offset": vmath(t, "SCALE", attr("velocity", True), scale=dt)})
g = node(t, "Store Named Attribute", {"Geometry": out(g), "Name": "age", "Value": fmath(t, "ADD", attr("age"), dt)}, data_type="FLOAT", domain="POINT")
dead = out(node(t, "Compare", {"A": attr("age"), "B": LIFE}, data_type="FLOAT", operation="GREATER_THAN"))
g = node(t, "Delete Geometry", {"Geometry": out(g), "Selection": dead})

# new particles: random points on a small disc, seed = frame, upward random velocity
frame = out(node(t, "Scene Time"), "Frame")
disc = node(t, "Mesh Circle", {"Vertices": 32, "Radius": 0.5}, fill_type="NGON")
new = node(t, "Distribute Points on Faces", {"Mesh": out(disc), "Density": 16.0, "Seed": fmath(t, "MULTIPLY", frame, 1.0)})
new = node(t, "Set Position", {"Geometry": out(new, "Points"), "Offset": (0, 0, 0.1)})
rv = node(t, "Random Value", {"Min": (-2.6, -2.6, 6.5), "Max": (2.6, 2.6, 8.8), "Seed": out(node(t, "Math", {0: frame, 1: 7.0}, operation="MULTIPLY"))}, data_type="FLOAT_VECTOR")
new = node(t, "Store Named Attribute", {"Geometry": out(new), "Name": "velocity", "Value": out(rv)}, data_type="FLOAT_VECTOR", domain="POINT")
new = node(t, "Store Named Attribute", {"Geometry": out(new), "Name": "age", "Value": 0.0}, data_type="FLOAT", domain="POINT")
join = node(t, "Join Geometry")
link(t, out(g), join.inputs[0])
link(t, out(new), join.inputs[0])
link(t, out(join), so.inputs["Geometry"])

# render: spheres, shrinking with age, colored by speed
ball = node(t, "Set Shade Smooth", {"Mesh": out(node(t, "UV Sphere", {"Segments": 12, "Rings": 8, "Radius": 0.11}))})
sc = fmath(t, "SUBTRACT", 1.0, fmath(t, "DIVIDE", attr("age"), LIFE))
inst = node(t, "Instance on Points", {"Points": out(so, "Geometry"), "Instance": out(ball), "Scale": xyz(t, sc, sc, sc)})
spd = out(node(t, "Vector Math", {0: attr("velocity", True)}, operation="LENGTH"), "Value")
col = node(t, "Store Named Attribute", {"Geometry": out(inst), "Name": "c", "Value": fmath(t, "DIVIDE", spd, 11.0)}, data_type="FLOAT", domain="INSTANCE")
mat = attr_material("Drops", "c", [(0.0, C["red"]), (0.5, C["orange"]), (1.0, C["yellow"])], roughness=0.35, emission=0.4, attr_type="INSTANCER")
finish(t, gout, set_material(t, out(col), mat))

sc = bpy.context.scene
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f)
sc.frame_set(sc.frame_start)
render_anim("emitter")
