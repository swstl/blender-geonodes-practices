"""Twist & remember: stripes captured before the twist follow the twisted column."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

reset()
camera((9.5, -9.5, 5.0), (0, 0, 3.0), lens=32)
ground(size=60)

obj = empty_mesh_object("Column")
t, gin, gout = gn(obj)

cyl = node(t, "Cylinder", {"Vertices": 96, "Side Segments": 160, "Radius": 0.9, "Depth": 6.0})
up = node(t, "Transform Geometry", {"Geometry": out(cyl, "Mesh"), "Translation": (0, 0, 3.0)})
pos = out(node(t, "Position"))
# 1) capture a stripe value from the ORIGINAL position
wave = node(t, "Wave Texture", {"Vector": pos, "Scale": 1.0, "Distortion": 0.0}, wave_type="BANDS", bands_direction="X")
cap = node(t, "Capture Attribute", {"Geometry": out(up)})
cap.domain = "POINT"
cap.capture_items.new("FLOAT", "Stripe")
link(t, out(wave, "Factor"), cap.inputs["Stripe"])
# 2) twist: rotate around Z by an angle that grows with height
z = out(node(t, "Separate XYZ", {"Vector": pos}), "Z")
rot = node(t, "Vector Rotate", {"Vector": pos, "Axis": (0, 0, 1), "Angle": fmath(t, "MULTIPLY", z, 0.75)}, rotation_type="AXIS_ANGLE")
twisted = node(t, "Set Position", {"Geometry": out(cap, "Geometry"), "Position": out(rot)})
# 3) store the captured value for the material
st = node(t, "Store Named Attribute", {"Geometry": out(twisted), "Name": "stripe", "Value": out(cap, "Stripe")}, data_type="FLOAT", domain="POINT")
smooth = node(t, "Set Shade Smooth", {"Mesh": out(st)})
mat = attr_material("Stripes", "stripe", [(0.0, C["white"]), (0.47, C["white"]), (0.53, C["red"]), (1.0, C["red"])], roughness=0.3)
finish(t, gout, set_material(t, out(smooth), mat))

render_still("twist-capture")
