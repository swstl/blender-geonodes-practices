"""Menger sponge, level 3: a Repeat zone instances the cube on 20 points."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

reset()
camera((2.3, -2.9, 1.7), (0, 0, -0.05), lens=50)
ground(z=-0.5)

obj = empty_mesh_object("Menger")
t, gin, gout = gn(obj)

# 26 surface vertices of a 3x3x3 cube lattice; face centers have 2 coords = 0, delete them -> 20 left
lat = node(t, "Cube", {"Size": (2 / 3, 2 / 3, 2 / 3), "Vertices X": 3, "Vertices Y": 3, "Vertices Z": 3})
p = out(node(t, "Position"))
sep = node(t, "Separate XYZ", {"Vector": p})
zeros = [fmath(t, "LESS_THAN", fmath(t, "ABSOLUTE", out(sep, c)), 0.01) for c in "XYZ"]
two = fmath(t, "GREATER_THAN", fmath(t, "ADD", fmath(t, "ADD", zeros[0], zeros[1]), zeros[2]), 1.5)
keep = node(t, "Delete Geometry", {"Geometry": out(lat, "Mesh"), "Selection": two}, domain="POINT")
pts = out(node(t, "Mesh to Points", {"Mesh": out(keep)}))

start = out(node(t, "Cube", {"Size": (1, 1, 1)}), "Mesh")
ri, ro = zone(t, "Repeat")
ri.inputs["Iterations"].default_value = 3
link(t, start, ri.inputs[1])
inst = node(t, "Instance on Points", {"Points": pts, "Instance": ri.outputs[1], "Scale": (1 / 3, 1 / 3, 1 / 3)})
link(t, out(node(t, "Realize Instances", {"Geometry": out(inst)})), ro.inputs[0])

merged = out(node(t, "Merge by Distance", {"Geometry": ro.outputs[0], "Distance": 0.0001}))
z = out(node(t, "Separate XYZ", {"Vector": out(node(t, "Position"))}), "Z")
h = out(node(t, "Store Named Attribute", {"Geometry": merged, "Name": "h", "Value": fmath(t, "ADD", z, 0.5)}, data_type="FLOAT", domain="POINT"))
mat = attr_material("Sponge", "h", [(0.0, C["teal"]), (1.0, C["orange"])], roughness=0.45)
finish(t, gout, set_material(t, h, mat))
render_still("menger")
