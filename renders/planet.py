"""Tiny planet: noise continents, ocean, snowy peaks, trees on gentle land, clouds."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

reset()
camera((0, -5.2, 1.7), (0, 0, 0), lens=50)
bpy.data.objects["Sun"].rotation_euler = (math.radians(65), math.radians(10), math.radians(25))
obj = empty_mesh_object("Planet")
t, gin, gout = gn(obj)

sph = node(t, "Ico Sphere", {"Radius": 1.0, "Subdivisions": 6})
pos = out(node(t, "Position"))
nz = node(t, "Noise Texture", {"Vector": pos, "Scale": 1.5, "Detail": 3, "Roughness": 0.4})
d = fmath(t, "MULTIPLY", fmath(t, "SUBTRACT", out(nz, "Factor"), 0.5), 0.9)
h = d  # height above sea level (sea radius = 1.0)
nrm = out(node(t, "Normal"))
moved = node(t, "Set Position", {"Geometry": out(sph), "Offset": vmath(t, "SCALE", nrm, scale=d)})
store = node(t, "Store Named Attribute", {"Geometry": out(moved), "Name": "h", "Value": h}, data_type="FLOAT", domain="POINT")
land = set_material(t, out(store), attr_material("Land", "h", [(0.0, C["yellow"]), (0.03, C["green"]), (0.09, C["green"]), (0.14, C["brown"]), (0.2, C["white"])], roughness=0.85))

ocean = set_material(t, out(node(t, "Ico Sphere", {"Radius": 1.0, "Subdivisions": 5})), material("Ocean", C["blue"], roughness=0.15))

# trees: gentle land only (height range + normal pointing away from the center)
dist = node(t, "Distribute Points on Faces", {"Mesh": out(store), "Density": 250, "Seed": 3})
pp = out(dist, "Points")
rot = out(dist, "Rotation")
# selection is evaluated on the points: use their own position length as height
plen = vmath(t, "LENGTH", out(node(t, "Position")))
ok = fmath(t, "MULTIPLY", fmath(t, "GREATER_THAN", plen, 1.015), fmath(t, "LESS_THAN", plen, 1.07))
slope = vmath(t, "DOT_PRODUCT", out(dist, "Normal"), vmath(t, "NORMALIZE", out(node(t, "Position"))))
ok = fmath(t, "MULTIPLY", ok, fmath(t, "GREATER_THAN", slope, 0.93))
cone = node(t, "Cone", {"Radius Bottom": 0.035, "Depth": 0.13, "Vertices": 7})
tr = set_material(t, node(t, "Transform Geometry", {"Geometry": out(cone, "Mesh"), "Translation": (0, 0, 0.065)}).outputs[0], material("Tree", (0.05, 0.28, 0.08), roughness=0.8))
rv = node(t, "Random Value", {"Min": 0.7, "Max": 1.4}, data_type="FLOAT")
trees = node(t, "Instance on Points", {"Points": pp, "Selection": ok, "Instance": tr, "Rotation": node(t, "Align Rotation to Vector", {"Vector": out(dist, "Normal")}).outputs[0], "Scale": node(t, "Combine XYZ", {"X": out(rv), "Y": out(rv), "Z": out(rv)}).outputs[0]})

# clouds: blobs floating above the surface
cd = node(t, "Distribute Points on Faces", {"Mesh": out(node(t, "Ico Sphere", {"Radius": 1.35, "Subdivisions": 3})), "Density": 3, "Seed": 8})
bl = node(t, "UV Sphere", {"Radius": 0.07})
crv = node(t, "Random Value", {"Min": 0.7, "Max": 2.0, "Seed": 2}, data_type="FLOAT")
cl = node(t, "Instance on Points", {"Points": out(cd, "Points"), "Rotation": node(t, "Align Rotation to Vector", {"Vector": out(cd, "Normal")}).outputs[0], "Instance": set_material(t, out(bl, "Mesh"), material("Cloud", C["white"], roughness=1)),
          "Scale": node(t, "Combine XYZ", {"X": fmath(t, "MULTIPLY", out(crv), 0.9), "Y": fmath(t, "MULTIPLY", out(crv), 0.7), "Z": fmath(t, "MULTIPLY", out(crv), 0.35)}).outputs[0]})

j = node(t, "Join Geometry")
for g in (land, ocean, out(trees), out(cl)):
    link(t, g, j.inputs[0])
finish(t, gout, out(node(t, "Realize Instances", {"Geometry": out(j)})))
render_still("planet")
