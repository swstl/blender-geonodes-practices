"""Procedural city block: roads, buildings on lots (taller near the center), street lamps, cars.
Simplified: lots come from a Grid of points (spacing 4, road width 1) instead of Mesh Boolean."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

reset()
camera((17, -20, 14), (0, 0, 0.5), lens=38)
bpy.data.lights["Sun"].energy = 2.2
bpy.data.worlds["World"].node_tree.nodes["Background"].inputs["Strength"].default_value = 0.5
ground(80, (0.015, 0.016, 0.02))
obj = empty_mesh_object("City")
t, gin, gout = gn(obj)
J = node(t, "Join Geometry")
add = lambda g: link(t, g, J.inputs[0])

def pts(sx, sy, nx, ny, off=(0, 0, 0)):
    g = node(t, "Grid", {"Size X": sx, "Size Y": sy, "Vertices X": nx, "Vertices Y": ny})
    return out(node(t, "Set Position", {"Geometry": out(g), "Offset": off}))

def color_store(inst, seed):
    c = node(t, "Random Value", {"Seed": seed}, data_type="FLOAT")
    return out(node(t, "Store Named Attribute", {"Geometry": inst, "Name": "c", "Value": out(c)}, data_type="FLOAT", domain="INSTANCE"))

# roads: flat slab
road = node(t, "Cube", {"Size": (18, 18, 0.05)})
add(set_material(t, out(node(t, "Transform Geometry", {"Geometry": out(road, "Mesh"), "Translation": (0, 0, 0.02)})), material("Road", (0.12, 0.12, 0.14), roughness=0.9)))

# buildings: one per lot, taller near the center
lots = pts(16, 16, 5, 5)
cube = out(node(t, "Transform Geometry", {"Geometry": out(node(t, "Cube", {"Size": (1, 1, 1)}), "Mesh"), "Translation": (0, 0, 0.5)}))
rv = node(t, "Random Value", {"Min": 0.0, "Max": 1.0, "Seed": 4}, data_type="FLOAT")
rw = node(t, "Random Value", {"Min": 2.0, "Max": 2.6, "Seed": 9}, data_type="FLOAT")
dist = vmath(t, "LENGTH", out(node(t, "Position")))
h = fmath(t, "ADD", fmath(t, "ADD", 0.7, fmath(t, "MULTIPLY", out(rv), 1.4)), fmath(t, "MULTIPLY", fmath(t, "MAXIMUM", fmath(t, "SUBTRACT", 9, dist), 0), 0.55))
b = node(t, "Instance on Points", {"Points": lots, "Instance": cube, "Scale": xyz(t, out(rw), out(rw), h)})
bm = attr_material("Bld", "c", [(0, C["grey"]), (0.3, C["white"]), (0.6, C["blue"]), (1.0, C["purple"])], roughness=0.5, attr_type="INSTANCER")
add(color_store(set_material(t, out(b), bm), 5))

# lamps: pole + glowing head, near the intersections and mid-block
lamp = node(t, "Join Geometry")
pole = node(t, "Cylinder", {"Radius": 0.04, "Depth": 1.4})
link(t, out(node(t, "Transform Geometry", {"Geometry": set_material(t, out(pole, "Mesh"), material("Pole", C["grey"])), "Translation": (0, 0, 0.7)})), lamp.inputs[0])
head = node(t, "UV Sphere", {"Radius": 0.16})
link(t, out(node(t, "Transform Geometry", {"Geometry": set_material(t, out(head, "Mesh"), material("Lamp", C["yellow"], emission=8)), "Translation": (0, 0, 1.45)})), lamp.inputs[0])
lp = node(t, "Join Geometry")
link(t, pts(12, 12, 4, 4, (0.7, 0.7, 0)), lp.inputs[0])
link(t, pts(12, 16, 4, 5, (-0.7, 0.7, 0)), lp.inputs[0])
lamps = node(t, "Instance on Points", {"Points": out(lp), "Instance": out(lamp)})
add(out(lamps))

# cars on the roads (random 60% of the mid-block spots)
car = node(t, "Cube", {"Size": (0.6, 1.2, 0.45)})
cars = pts(12, 16, 4, 5, (0.3, 0, 0.25))
keep = node(t, "Random Value", {"Probability": 0.9, "Seed": 2}, data_type="BOOLEAN")
cars = out(node(t, "Instance on Points", {"Points": cars, "Selection": out(keep, "Value"), "Instance": out(car, "Mesh")}))
cm = attr_material("Car", "c", [(0, C["red"]), (0.5, C["yellow"]), (1.0, C["orange"])], roughness=0.35, emission=0.4, attr_type="INSTANCER")
add(color_store(set_material(t, cars, cm), 11))

finish(t, gout, out(J))
render_still("city")
