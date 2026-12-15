"""Hex tile floor with random heights and shades."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

reset()
camera((14, -14, 11), (0, 0, 0.2), lens=36)
obj = empty_mesh_object("Hex")
t, gin, gout = gn(obj)
N, R = 14, 0.6
DX, DY = 3 ** 0.5 * R, 1.5 * R
grid = node(t, "Grid", {"Size X": (N - 1) * DX, "Size Y": (N - 1) * DY, "Vertices X": N, "Vertices Y": N})
idx = out(node(t, "Index"))
odd = fmath(t, "MODULO", fmath(t, "MODULO", idx, N), 2)  # Grid index runs along Y first
moved = node(t, "Set Position", {"Geometry": out(grid), "Offset": xyz(t, x=fmath(t, "MULTIPLY", odd, DX / 2))})
cyl = node(t, "Cylinder", {"Vertices": 6, "Radius": R * 0.94, "Depth": 1.0})
base = node(t, "Transform Geometry", {"Geometry": out(cyl, "Mesh"), "Translation": (0, 0, 0.5), "Rotation": (0, 0, 0.5236)})
rh = node(t, "Random Value", {"Min": 0.15, "Max": 0.9, "ID": idx}, data_type="FLOAT")
inst = node(t, "Instance on Points", {"Points": out(moved), "Instance": out(base), "Scale": xyz(t, 1, 1, out(rh))})
rc = node(t, "Random Value", {"Min": 0.0, "Max": 1.0, "ID": idx, "Seed": 7}, data_type="FLOAT")
st = node(t, "Store Named Attribute", {"Geometry": out(inst), "Name": "c", "Value": out(rc)}, data_type="FLOAT", domain="INSTANCE")
mat = attr_material("Hex", "c", [(0, C["teal"]), (0.5, C["blue"]), (1, C["purple"])], roughness=0.45, attr_type="INSTANCER")
finish(t, gout, set_material(t, out(st), mat))
render_still("hex-tiles")
