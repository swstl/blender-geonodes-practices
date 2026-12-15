"""Brick wall in running bond."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

reset()
camera((2.5, -8.5, 2.6), (0, 0, 1.3), lens=38)
ground()
obj = empty_mesh_object("Wall")
t, gin, gout = gn(obj)
COLS, ROWS, BW, BH, BD = 12, 16, 0.5, 0.14, 0.25
grid = node(t, "Grid", {"Size X": (COLS - 1) * BW, "Size Y": (ROWS - 1) * (BH + 0.02), "Vertices X": COLS, "Vertices Y": ROWS})
idx = out(node(t, "Index"))
odd = fmath(t, "MODULO", fmath(t, "MODULO", idx, ROWS), 2)  # Grid index runs along Y first
moved = node(t, "Set Position", {"Geometry": out(grid), "Offset": xyz(t, x=fmath(t, "MULTIPLY", odd, BW / 2))})
# stand the grid upright: rotate 90 deg around X, lift so the bottom row sits on the ground
up = node(t, "Transform Geometry", {"Geometry": out(moved), "Rotation": (1.5708, 0, 0), "Translation": (0, 0, (ROWS - 1) * (BH + 0.02) / 2 + BH / 2)})
cube = node(t, "Cube", {"Size": (BW - 0.012, BD, BH)})
bev = node(t, "Mesh Bevel", {"Mesh": out(cube), "Offset": 0.007, "Segments": 2})
rr = node(t, "Random Value", data_type="FLOAT_VECTOR", inputs=None)
rr.inputs["Min"].default_value = (-0.03, -0.03, -0.03); rr.inputs["Max"].default_value = (0.03, 0.03, 0.03)
rs = node(t, "Random Value", data_type="FLOAT_VECTOR")
rs.inputs["Min"].default_value = (0.96, 0.9, 0.97); rs.inputs["Max"].default_value = (1.02, 1.1, 1.0)
inst = node(t, "Instance on Points", {"Points": out(up), "Instance": out(bev), "Rotation": out(rr), "Scale": out(rs)})
rc = node(t, "Random Value", {"Min": 0.0, "Max": 1.0}, data_type="FLOAT")
st = node(t, "Store Named Attribute", {"Geometry": out(inst), "Name": "c", "Value": out(rc)}, data_type="FLOAT", domain="INSTANCE")
real = node(t, "Realize Instances", {"Geometry": out(st)})
mat = attr_material("Brick", "c", [(0, C["red"]), (0.5, C["orange"]), (1, C["brown"])], roughness=0.8)
finish(t, gout, set_material(t, out(real), mat))
render_still("brick-wall")
