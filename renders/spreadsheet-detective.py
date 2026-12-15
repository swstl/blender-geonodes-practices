"""Spreadsheet detective: 10x10 grid colored by point index."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

reset()
camera((0, -10, 15), (0, 0, 0), lens=45)
ground(z=-0.3)
obj = empty_mesh_object("Grid")
t, gin, gout = gn(obj)
grid = node(t, "Grid", {"Size X": 9, "Size Y": 9, "Vertices X": 10, "Vertices Y": 10})
count = node(t, "Domain Size", {"Geometry": out(grid)}, component="MESH")
idx = fmath(t, "DIVIDE", out(node(t, "Index")), fmath(t, "SUBTRACT", out(count, "Point Count"), 1))
st = node(t, "Store Named Attribute", {"Geometry": out(grid), "Name": "idx", "Value": idx}, data_type="FLOAT", domain="POINT")
pts = node(t, "Mesh to Points", {"Mesh": out(st), "Radius": 0.35})
sph = node(t, "UV Sphere", {"Radius": 0.38, "Segments": 24, "Rings": 12})
inst = node(t, "Instance on Points", {"Points": out(pts), "Instance": out(sph)})
# instances do not inherit point attributes through Mesh to Points? they do (propagated to instance domain)
mat = attr_material("Idx", "idx", [(0, (0.02, 0.03, 0.10)), (0.5, C["teal"]), (1, C["yellow"])], roughness=0.35, emission=0.6, attr_type="INSTANCER")
finish(t, gout, set_material(t, out(inst), mat))
render_still("spreadsheet-detective")
