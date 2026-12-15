"""Growing vine: a spiral curve is trimmed by time, tapered, meshed, and leaves pop up along it."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

N = 72
reset(frames=(1, N))
camera((7.5, -9.0, 4.0), (0, 0, 2.6), lens=38)
ground(size=60)

obj = empty_mesh_object("Vine")
t, gin, gout = gn(obj)

spiral = node(t, "Spiral", {"Resolution": 200, "Rotations": 3, "Start Radius": 1.8, "End Radius": 0.9, "Height": 5.0})
# growth 0..1 over frames 1..60 (then it rests)
frame = out(node(t, "Scene Time"), "Frame")
grow = out(node(t, "Map Range", {"Value": frame, "From Min": 1, "From Max": 60, "To Min": 0.0, "To Max": 1.0}))
trim = node(t, "Trim Curve", {"Curve": out(spiral), "End": grow})

# taper: thick at the root, pointed tip (Float Curve of Spline Parameter factor)
fc = node(t, "Float Curve", {"Factor": 1.0, "Value": out(node(t, "Spline Parameter"), "Factor")})
cv = fc.mapping.curves[0]
cv.points[0].location = (0, 1.0)
cv.points[1].location = (1, 0.0)
cv.points.new(0.8, 0.55)
fc.mapping.update()
rad = fmath(t, "MULTIPLY", out(fc), 0.17)
sized = node(t, "Set Curve Radius", {"Curve": out(trim), "Radius": rad})
tube = node(t, "Curve to Mesh", {"Curve": out(sized), "Profile Curve": out(node(t, "Curve Circle", {"Resolution": 10, "Radius": 1.0}), "Curve"), "Scale": out(node(t, "Radius"))})
tube = node(t, "Set Shade Smooth", {"Mesh": out(tube)})
vine = set_material(t, out(tube), material("Vine", (0.12, 0.34, 0.07), roughness=0.5))

# leaves: points on the trimmed curve, every few of them, spinning around the stem
pts = node(t, "Curve to Points", {"Curve": out(sized), "Count": 36}, mode="COUNT")
idx = out(node(t, "Index"))
leaf = node(t, "UV Sphere", {"Segments": 12, "Rings": 6, "Radius": 0.5})
leaf = node(t, "Transform Geometry", {"Geometry": out(leaf, "Mesh"), "Scale": (1.0, 0.5, 0.05), "Translation": (0.0, 0.0, 0.0)})
leaf = node(t, "Transform Geometry", {"Geometry": out(leaf), "Translation": (0.25, 0.4, 0.0)})
every3 = out(node(t, "Compare", {"A": fmath(t, "MODULO", idx, 2), "B": 0.5}, data_type="FLOAT", operation="LESS_THAN"))
# leaves near the tip are young and small
age = fmath(t, "SUBTRACT", 1.0, fmath(t, "DIVIDE", idx, 35.0))
lp = node(t, "Instance on Points", {"Points": out(pts, "Points"), "Selection": every3, "Instance": out(leaf),
                                    "Rotation": out(pts, "Rotation"),
                                    "Scale": xyz(t, *(fmath(t, "MINIMUM", fmath(t, "MULTIPLY", age, 5.0), 1.0),) * 3)})
spin = node(t, "Rotate Instances", {"Instances": out(lp), "Rotation": xyz(t, x=fmath(t, "MULTIPLY", idx, 2.4)), "Local Space": True})
leaves = set_material(t, out(spin), material("Leaf", (0.25, 0.6, 0.12), roughness=0.5))

join = node(t, "Join Geometry")
link(t, vine, join.inputs[0])
link(t, leaves, join.inputs[0])
finish(t, gout, out(join))

render_anim("growing-vine")
