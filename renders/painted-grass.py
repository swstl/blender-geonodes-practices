"""Painted grass: weight-painted letter on a plane, grass only where weight > 0."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

reset()
camera((0, -9.5, 9.0), (0, 0.2, 0), lens=40)

# plane with a vertex group painted in the shape of a "G": weight falls off from the stroke center
plane = mesh_object("Patch", "grid", x_subdivisions=120, y_subdivisions=120, size=8)
plane.data.materials.append(material("Soil", (0.16, 0.09, 0.05), roughness=0.95))
vg = plane.vertex_groups.new(name="grass")
import math  # noqa: E402


def weight(x, y):
    r = math.hypot(x, y)
    a = math.atan2(y, x)
    d_ring = abs(r - 2.4)
    if abs(a) < 0.5 and x > 0:  # opening of the G -> gap above, bar below
        d_ring = 9
    d = d_ring
    # horizontal bar of the G
    if 0 <= x <= 2.4 and True:
        d = min(d, math.hypot(y + 0.0, 0) if x > 0.2 else 9)
    return max(0.0, 1 - d / 0.8)


for v in plane.data.vertices:
    w = weight(v.co.x, v.co.y)
    if w > 0:
        vg.add([v.index], w, "REPLACE")

t, gin, gout = gn(plane)
dens = out(node(t, "Named Attribute", {"Name": "grass"}, data_type="FLOAT"), "Attribute")
pts = node(t, "Distribute Points on Faces", {"Mesh": out(gin), "Density": fmath(t, "MULTIPLY", dens, 900.0), "Seed": 4})
blade = node(t, "Cone", {"Vertices": 4, "Radius Bottom": 0.035, "Radius Top": 0.0, "Depth": 1.0})
# move cone so its base sits on the point
blade_up = node(t, "Transform Geometry", {"Geometry": out(blade, "Mesh"), "Translation": (0, 0, 0.5)})
sc = node(t, "Random Value", {"Min": 0.25, "Max": 0.7, "Seed": 2}, data_type="FLOAT")
rot = node(t, "Random Value", {"Min": (-0.35, -0.35, 0), "Max": (0.35, 0.35, 6.28), "Seed": 5}, data_type="FLOAT_VECTOR")
inst = node(t, "Instance on Points", {"Points": out(pts, "Points"), "Instance": out(blade_up),
                                       "Rotation": out(rot), "Scale": xyz(t, 1, 1, out(sc, "Value"))})
col = node(t, "Store Named Attribute", {"Geometry": out(inst), "Name": "c",
                                        "Value": out(node(t, "Random Value", {"Seed": 8}))},
           data_type="FLOAT", domain="INSTANCE")
gm = attr_material("Grass", "c", [(0.0, (0.10, 0.34, 0.06)), (1.0, (0.35, 0.6, 0.12))], roughness=0.6, attr_type="INSTANCER")
grass = set_material(t, out(col), gm)
joined = node(t, "Join Geometry")
link(t, out(gin), joined.inputs[0])
link(t, grass, joined.inputs[0])
finish(t, gout, out(joined))

render_still("painted-grass")
