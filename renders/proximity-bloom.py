"""Proximity bloom: spheres swell and change color as an Empty passes over them."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

N = 72
reset(frames=(1, N))
camera((8.5, -8.5, 7.5), (0, 0, -0.6), lens=38)
ground(color=(0.07, 0.075, 0.09))

# The Empty circles over the field once per loop. A small glowing ball shows where it is.
tracker = empty("Tracker")
for f in range(1, N + 2):
    a = 2 * math.pi * (f - 1) / N
    tracker.location = (2.6 * math.cos(a), 2.6 * math.sin(a) * 0.8, 1.2)
    tracker.keyframe_insert("location", frame=f)
ball = mesh_object("Marker", "uv_sphere", radius=0.16, segments=24, ring_count=12)
ball.parent = tracker
ball.location = (0, 0, 0)
ball.data.materials.append(material("Marker", C["yellow"], emission=2.0))
bpy.ops.object.shade_smooth()

obj = empty_mesh_object("Bloom")
t, gin, gout = gn(obj)

R = 0.15
grid = node(t, "Grid", {"Size X": 9, "Size Y": 9, "Vertices X": 17, "Vertices Y": 17})
info = node(t, "Object Info")
info.inputs["Object"].default_value = tracker
dist = vmath(t, "DISTANCE", out(node(t, "Position")), out(info, "Location"))
near = node(t, "Map Range", {"Value": dist, "From Min": 0.7, "From Max": 3.0, "To Min": 1.0, "To Max": 0.0})
curve = node(t, "Float Curve", {"Value": out(near)})
pts = curve.mapping.curves[0].points
pts[0].location = (0, 0)
pts[1].location = (1, 1)
pts.new(0.45, 0.12)
pts.new(0.8, 0.75)
curve.mapping.update()
bloom = out(curve)

sphere = node(t, "UV Sphere", {"Segments": 20, "Rings": 10, "Radius": R})
scale = fmath(t, "MULTIPLY_ADD", bloom, 1.6, 0.9)
inst = node(t, "Instance on Points", {"Points": out(grid), "Instance": out(sphere), "Scale": scale})
# lift each sphere by its own radius so it sits on the ground
lifted = node(t, "Translate Instances", {"Instances": out(inst), "Translation": xyz(t, z=fmath(t, "MULTIPLY", scale, R))})
store = node(t, "Store Named Attribute", {"Geometry": out(lifted), "Name": "bloom", "Value": bloom},
             data_type="FLOAT", domain="INSTANCE")
smooth = node(t, "Set Shade Smooth", {"Mesh": out(store)})
mat = attr_material("Bloom", "bloom", [(0.0, C["teal"]), (0.4, C["purple"]), (1.0, C["orange"])],
                    roughness=0.35, attr_type="INSTANCER")
finish(t, gout, set_material(t, out(smooth), mat))

render_anim("proximity-bloom")
