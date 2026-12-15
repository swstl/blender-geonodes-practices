"""Disintegrate: Suzanne breaks into faces that shrink and drift up, bottom to top."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

N = 72
reset(frames=(1, N))
camera((0, -7.0, 2.4), (0, 0, 0.7), lens=45)
ground(size=60, z=-0.75)

obj = mesh_object("Suzanne", "monkey")
t, gin, gout = gn(obj)

sub = node(t, "Subdivision Surface", {"Mesh": out(gin), "Level": 1})
split = node(t, "Split Edges", {"Mesh": out(sub)})
cap = node(t, "Capture Attribute", {"Geometry": out(split)})
cap.domain = "FACE"
cap.capture_items.new("FLOAT", "Height")
cap.capture_items.new("FLOAT", "Rand")
link(t, out(node(t, "Separate XYZ", {"Vector": out(node(t, "Position"))}), "Z"), cap.inputs["Height"])
link(t, out(node(t, "Random Value", {"Min": 0.0, "Max": 1.0, "Seed": 3}), "Value"), cap.inputs["Rand"])

# sweep line rises from below the mesh to above it; progress 0..1 over 0.7 units behind the line
frame = out(node(t, "Scene Time"), "Frame")
sweep = out(node(t, "Map Range", {"Value": frame, "From Min": 1, "From Max": N, "To Min": -0.9, "To Max": 1.9}))
prog = out(node(t, "Map Range", {"Value": fmath(t, "SUBTRACT", sweep, out(cap, "Height")),
                                  "From Min": 0.0, "From Max": 0.7, "To Min": 0.0, "To Max": 1.0}))
rnd = out(cap, "Rand")
shrunk = node(t, "Scale Elements", {"Geometry": out(cap, "Geometry"), "Scale": fmath(t, "SUBTRACT", 1.0, prog)})
lift = vmath(t, "SCALE", xyz(t, fmath(t, "SUBTRACT", rnd, 0.5), 0.3, fmath(t, "ADD", 0.5, rnd)), scale=fmath(t, "MULTIPLY", prog, 0.9))
moved = node(t, "Set Position", {"Geometry": out(shrunk), "Offset": lift})
st = node(t, "Store Named Attribute", {"Geometry": out(moved), "Name": "p", "Value": prog}, data_type="FLOAT", domain="POINT")
mat = attr_material("Ash", "p", [(0.0, C["teal"]), (0.12, C["teal"]), (0.3, C["orange"]), (0.7, C["red"]), (1.0, C["grey"])],
                    roughness=0.45, emission=0.0)
finish(t, gout, set_material(t, out(st), mat))

render_anim("disintegrate")
