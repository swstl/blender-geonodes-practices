"""Typewriter text: letters drop in one by one with a little bounce."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

N = 96
DELAY = 4  # frames between letters
reset(frames=(1, N))
camera((2.5, -13.5, 3.2), (0, 0, 0.9), lens=50)
ground(size=80, z=-0.05)

obj = empty_mesh_object("Text")
obj.rotation_euler.x = math.radians(90)
t, gin, gout = gn(obj)

txt = node(t, "String to Curves", {"String": "Geometry Nodes", "Size": 1.3, "Align X": "Center"})
fill = node(t, "Fill Curve", {"Curve": out(txt, "Curve Instances")})
ext = node(t, "Extrude Mesh", {"Mesh": out(fill), "Offset Scale": 0.35})

# per letter: local time -> 0..1 -> bounce curve
frame = out(node(t, "Scene Time"), "Frame")
local = fmath(t, "SUBTRACT", frame, fmath(t, "MULTIPLY", out(node(t, "Index")), DELAY))
u = out(node(t, "Map Range", {"Value": local, "From Min": 0.0, "From Max": 14.0, "To Min": 0.0, "To Max": 1.0}))
fc = node(t, "Float Curve", {"Factor": 1.0, "Value": u})
cv = fc.mapping.curves[0]
cv.points[0].location = (0, 0)
cv.points[1].location = (1, 1)
cv.points.new(0.45, 1.25)
cv.points.new(0.7, 0.92)
fc.mapping.update()
v = out(fc)
sc = node(t, "Scale Instances", {"Instances": out(ext), "Scale": xyz(t, *(fmath(t, "MINIMUM", v, 1.0),) * 3)})
drop = node(t, "Translate Instances", {"Instances": out(sc), "Translation": xyz(t, y=fmath(t, "MULTIPLY", fmath(t, "SUBTRACT", 1.0, v), 4.0))})
store = node(t, "Store Named Attribute", {"Geometry": out(drop), "Name": "c",
                                         "Value": fmath(t, "DIVIDE", out(node(t, "Index")), 13.0)},
             data_type="FLOAT", domain="INSTANCE")
mat = attr_material("Letters", "c", [(0.0, C["orange"]), (0.5, C["yellow"]), (1.0, C["teal"])], roughness=0.35, attr_type="INSTANCER")
finish(t, gout, set_material(t, out(store), mat))

render_anim("typewriter")
