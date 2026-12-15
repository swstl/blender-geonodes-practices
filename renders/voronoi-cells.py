"""Cracked ground: grid faces grouped by nearest cell center, split to instances, shrunk, lifted, tilted."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

reset()
camera((7, -9, 8.5), (0, 0, 0), lens=38)
ground(z=-0.05, color=C["dark"])

obj = empty_mesh_object("Cracked")
t, gin, gout = gn(obj)
H = 5.0
grid = out(node(t, "Grid", {"Size X": 2 * H, "Size Y": 2 * H, "Vertices X": 101, "Vertices Y": 101}))
base = out(node(t, "Grid", {"Size X": 2 * H, "Size Y": 2 * H, "Vertices X": 2, "Vertices Y": 2}))
centers = out(node(t, "Distribute Points on Faces", {"Mesh": base, "Density": 0.75, "Seed": 8}, distribute_method="RANDOM"), "Points")

# every face asks: which center is nearest? (Position on the face domain = face center)
cell = out(node(t, "Sample Nearest", {"Geometry": centers, "Sample Position": out(node(t, "Position"))}, domain="POINT"))
g = out(node(t, "Store Named Attribute", {"Geometry": grid, "Name": "cell", "Value": cell}, data_type="INT", domain="FACE"))
split = node(t, "Split to Instances", {"Mesh": g, "Group ID": cell}, domain="FACE") if False else node(t, "Split to Instances", {"Geometry": g, "Group ID": out(node(t, "Named Attribute", {"Name": "cell"}, data_type="INT"))}, domain="FACE")
inst = out(split, "Instances")
gid = out(split, "Group ID")

# cell centers per instance
ctr = out(node(t, "Sample Index", {"Geometry": centers, "Value": out(node(t, "Position")), "Index": gid}, data_type="FLOAT_VECTOR", domain="POINT"))
inst = out(node(t, "Scale Instances", {"Instances": inst, "Scale": (0.9, 0.9, 1.0), "Center": ctr}, ))
rv = node(t, "Random Value", {"Min": (-0.07, -0.07, 0), "Max": (0.07, 0.07, 0), "Seed": 5}, data_type="FLOAT_VECTOR")
inst = out(node(t, "Rotate Instances", {"Instances": inst, "Rotation": out(rv), "Pivot Point": ctr}))
lift = out(node(t, "Random Value", {"Min": 0.0, "Max": 0.18, "Seed": 6}, data_type="FLOAT"))
inst = out(node(t, "Translate Instances", {"Instances": inst, "Translation": xyz(t, z=lift)}))
shade = out(node(t, "Random Value", {"Min": 0.0, "Max": 1.0, "Seed": 9}, data_type="FLOAT"))
inst = out(node(t, "Store Named Attribute", {"Geometry": inst, "Name": "v", "Value": shade}, data_type="FLOAT", domain="INSTANCE"))
real = out(node(t, "Realize Instances", {"Geometry": inst}))
ext = node(t, "Extrude Mesh", {"Mesh": real, "Offset Scale": 0.3}, mode="FACES")
ext.inputs["Individual"].default_value = False
mat = attr_material("Earth", "v", [(0.0, C["brown"]), (1.0, (0.55, 0.32, 0.14))], roughness=0.9)
finish(t, gout, set_material(t, out(ext, "Mesh"), mat))
render_still("voronoi-cells")
