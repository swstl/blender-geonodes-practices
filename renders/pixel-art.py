"""assets/slime.png -> one colored cube per pixel, brighter = taller, transparent skipped."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
reset(frames=(1, 1))
camera((6, -17, 19), (0, 0, 0), lens=42)
ground(60, z=-0.01)
img = bpy.data.images.load(os.path.join(ASSETS, "slime.png"))
W, Hh = img.size
obj = empty_mesh_object("Pixels")
t, gin, gout = gn(obj)
grid = node(t, "Grid", {"Size X": W - 1, "Size Y": Hh - 1, "Vertices X": W, "Vertices Y": Hh})
pos = node(t, "Position")
sp = node(t, "Separate XYZ", {"Vector": out(pos)})
u = fmath(t, "DIVIDE", fmath(t, "ADD", out(sp, "X"), W / 2), W)
v = fmath(t, "DIVIDE", fmath(t, "ADD", out(sp, "Y"), Hh / 2), Hh)
tex = node(t, "GeometryNodeImageTexture", {"Vector": xyz(t, u, v)}, interpolation="Closest")
tex.inputs["Image"].default_value = img
alpha = out(tex, "Alpha"); col = out(tex, "Color")
cmp_ = node(t, "Compare", {0: alpha, 1: 0.5}, operation="LESS_THAN", data_type="FLOAT")
dele = node(t, "Delete Geometry", {"Geometry": out(grid), "Selection": out(cmp_, "Result")}, domain="POINT")
# brightness -> height
sc = node(t, "Separate Color", {"Color": col})
lum = fmath(t, "ADD", fmath(t, "MULTIPLY", out(sc, "Red"), 0.3), fmath(t, "ADD", fmath(t, "MULTIPLY", out(sc, "Green"), 0.59), fmath(t, "MULTIPLY", out(sc, "Blue"), 0.11)))
h = fmath(t, "MULTIPLY_ADD", lum, 1.1, 0.35)
cube = node(t, "Cube", {"Size": (0.95, 0.95, 1.0)})
cb = node(t, "Transform Geometry", {"Geometry": out(cube), "Translation": (0, 0, 0.5)})
inst = node(t, "Instance on Points", {"Points": out(dele), "Instance": out(cb), "Scale": xyz(t, 1, 1, h)})
st = node(t, "Store Named Attribute", {"Geometry": out(inst), "Name": "col", "Value": col}, data_type="FLOAT_COLOR", domain="INSTANCE")
finish(t, gout, set_material(t, out(st), color_attr_material("Px", "col", 0.6, attr_type="INSTANCER")))
render_still("pixel-art")
