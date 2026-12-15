"""Bookshelf filler: random widths packed with Accumulate Field, deleted past the shelf end."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

reset()
camera((0, -19, 4.5), (0, 0, 1.7), lens=40)
SHELF = 12.0
# shelf frame
for n, loc, size in [("Floor", (0, 0.2, -0.1), (SHELF + 0.6, 1.6, 0.2)), ("Top", (0, 0.2, 3.6), (SHELF + 0.6, 1.6, 0.2)),
                     ("L", (-SHELF / 2 - 0.2, 0.2, 1.75), (0.2, 1.6, 3.9)), ("R", (SHELF / 2 + 0.2, 0.2, 1.75), (0.2, 1.6, 3.9)),
                     ("Back", (0, 0.95, 1.75), (SHELF + 0.6, 0.1, 3.9))]:
    o = mesh_object(n, "cube", size=1, location=loc); o.scale = size
    o.data.materials.append(material("Wood", C["brown"], roughness=0.6))
obj = empty_mesh_object("Books")
t, gin, gout = gn(obj)
N = 40
line = node(t, "Mesh Line", {"Count": N})
w = node(t, "Random Value", {"Min": 0.25, "Max": 0.7, "Seed": 3}, data_type="FLOAT")
h = node(t, "Random Value", {"Min": 2.0, "Max": 3.2, "Seed": 4}, data_type="FLOAT")
acc = node(t, "Accumulate Field", {"Value": out(w, "Value")}, data_type="FLOAT", domain="POINT")
# trailing = running total including this book; position = trailing - width/2, shifted to shelf start
cx = fmath(t, "SUBTRACT", fmath(t, "SUBTRACT", out(acc, "Trailing"), fmath(t, "MULTIPLY", out(w, "Value"), 0.5)), SHELF / 2)
setp = node(t, "Set Position", {"Geometry": out(line), "Position": xyz(t, x=cx)})
over = node(t, "Compare", {"A": out(acc, "Trailing"), "B": SHELF}, operation="GREATER_THAN", data_type="FLOAT")
dele = node(t, "Delete Geometry", {"Geometry": out(setp), "Selection": out(over)})
cube = node(t, "Cube", {"Size": (1, 1, 1)})
sz = xyz(t, x=fmath(t, "SUBTRACT", out(w, "Value"), 0.03), y=1.2, z=out(h, "Value"))
# lift each book so it sits on the shelf: z = height / 2
lift = node(t, "Set Position", {"Geometry": out(dele), "Offset": xyz(t, z=fmath(t, "MULTIPLY", out(h, "Value"), 0.5))})
inst = node(t, "Instance on Points", {"Points": out(lift), "Instance": out(cube), "Scale": sz})
col = node(t, "Random Value", {"Min": (0, 0, 0), "Max": (1, 1, 1), "Seed": 5}, data_type="FLOAT_VECTOR")
st = node(t, "Store Named Attribute", {"Geometry": out(inst), "Name": "tint", "Value": out(node(t, "Random Value", {"Seed": 9, "Min": 0.0, "Max": 1.0}, data_type="FLOAT"), "Value")},
          data_type="FLOAT", domain="INSTANCE")
mat = attr_material("Book", "tint", [(0, C["red"]), (0.25, C["orange"]), (0.5, C["teal"]), (0.75, C["blue"]), (1, C["purple"])], roughness=0.55, attr_type="INSTANCER")
finish(t, gout, set_material(t, out(st), mat))
render_still("bookshelf")
