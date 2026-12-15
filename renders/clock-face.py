"""Clock face: 60 ticks pointing at the center, long every 5th, three hands from Scene Time."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

N = 72
reset(frames=(1, N))
camera((0, -4, 14), (0, 0, 0), lens=36)
ground(z=-0.2)
s = bpy.context.scene
# Seconds hand does one full turn in the loop: speed up so 1 turn = N frames (a real clock would take 60 s).
fps_scale = 60 / (N / s.render.fps)  # seconds-of-clock per real second
obj = empty_mesh_object("Clock")
t, gin, gout = gn(obj)
circ = node(t, "Mesh Circle", {"Vertices": 60, "Radius": 4.0})
idx = out(node(t, "Index"))
is5 = node(t, "Compare", {"A": fmath(t, "MODULO", idx, 5), "B": 0.0}, operation="EQUAL", data_type="FLOAT")
sw = node(t, "Switch", {"Switch": out(is5), "False": (0.08, 0.35, 0.08), "True": (0.18, 0.8, 0.12)}, input_type="VECTOR")
align = node(t, "Align Rotation to Vector", {"Vector": out(node(t, "Position"))}, axis="Y")
align.pivot_axis = "AUTO"
tick = node(t, "Cube", {"Size": (1, 1, 0.1)})
inst = node(t, "Instance on Points", {"Points": out(circ, "Mesh"), "Instance": out(tick), "Rotation": out(align), "Scale": out(sw)})
ticks = set_material(t, out(inst), material("Tick", C["white"], roughness=0.5))

def hand(length, width, turns_per_clock_second, color, z, phase=0.0):
    # clock-seconds -> angle (clockwise from 12): -2pi * seconds * rate
    secs = fmath(t, "MULTIPLY", out(node(t, "Scene Time"), "Seconds"), fps_scale)
    a = fmath(t, "ADD", fmath(t, "MULTIPLY", secs, -2 * math.pi * turns_per_clock_second), -phase)
    b = node(t, "Cube", {"Size": (width, length, 0.12)})
    b = node(t, "Transform Geometry", {"Geometry": out(b), "Translation": (0, length / 2 - length * 0.12, z)})
    b = node(t, "Transform Geometry", {"Geometry": out(b), "Rotation": xyz(t, z=a)})
    return set_material(t, out(b), material("H" + str(z), color, roughness=0.4))
rim = node(t, "Cylinder", {"Radius": 4.6, "Depth": 0.2, "Vertices": 64})
rim = node(t, "Transform Geometry", {"Geometry": out(rim, "Mesh"), "Translation": (0, 0, -0.15)})
rim = set_material(t, out(rim), material("Face", C["grey"], roughness=0.6))
cap = node(t, "Cylinder", {"Radius": 0.3, "Depth": 0.3, "Vertices": 24})
cap = set_material(t, out(node(t, "Transform Geometry", {"Geometry": out(cap, "Mesh"), "Translation": (0, 0, 0.3)})), material("Cap", C["yellow"], roughness=0.3))
join = node(t, "Join Geometry")
for g in (ticks, rim, cap,
          hand(3.9, 0.12, 1 / 60, C["red"], 0.12),       # seconds
          hand(3.6, 0.22, 1 / 3600, C["white"], 0.2, 1.2),    # minutes
          hand(2.4, 0.3, 1 / 43200, C["teal"], 0.28, -0.5 + 6.28)):   # hours
    t.links.new(g, join.inputs[0])
finish(t, gout, out(join))
render_anim("clock-face")
