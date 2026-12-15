"""Fence along a curve: posts every ~1 m rotated with the curve, two rails, bigger end posts."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

reset()
camera((0, -17, 9), (0, 0, 0.5), lens=38)
ground(z=0)
obj = empty_mesh_object("Fence")
t, gin, gout = gn(obj)
# wavy curve: a line resampled, then bent in Y with a sine
line = node(t, "Curve Line", {"Start": (-8, 0, 0), "End": (8, 0, 0)})
rs = node(t, "Resample Curve", {"Curve": out(line), "Count": 80})
x = node(t, "Separate XYZ", {"Vector": out(node(t, "Position"))})
y = fmath(t, "ADD", fmath(t, "MULTIPLY", fmath(t, "SINE", fmath(t, "MULTIPLY", out(x, "X"), 0.45)), 2.5),
          fmath(t, "MULTIPLY", out(x, "X"), 0.0))
curve = node(t, "Set Position", {"Geometry": out(rs), "Offset": xyz(t, y=y)})
sn = node(t, "Set Curve Normal", {"Curve": out(curve)}, mode="Z_UP") if False else node(t, "Set Curve Normal", {"Curve": out(curve)})
sn.inputs["Mode"].default_value = "Z Up"
curve = sn
c2p = node(t, "Curve to Points", {"Curve": out(curve), "Length": 1.0}, mode="LENGTH")
tg = node(t, "Separate XYZ", {"Vector": out(c2p, "Tangent")})
zrot = xyz(t, z=fmath(t, "ARCTAN2", out(tg, "Y"), out(tg, "X")))
post = node(t, "Cube", {"Size": (0.18, 0.18, 1.5)})
post_t = node(t, "Transform Geometry", {"Geometry": out(post), "Translation": (0, 0, 0.75)})
big = node(t, "Cube", {"Size": (0.36, 0.36, 2.0)})
big_t = node(t, "Transform Geometry", {"Geometry": out(big), "Translation": (0, 0, 1.0)})
ends = node(t, "Endpoint Selection", {"Start Size": 1, "End Size": 1})
posts = node(t, "Instance on Points", {"Points": out(c2p, "Points"), "Instance": out(post_t), "Rotation": zrot})
# big end posts: delete normal posts at the ends and add big ones there
c2p_ends = node(t, "Instance on Points", {"Points": out(c2p, "Points"), "Instance": out(big_t), "Selection": out(ends), "Rotation": zrot})
posts = node(t, "Instance on Points", {"Points": out(c2p, "Points"), "Instance": out(post_t), "Rotation": zrot,
             "Selection": fmath(t, "SUBTRACT", 1.0, out(ends))})
prof = node(t, "Quadrilateral", {"Width": 0.14, "Height": 0.08})
rail = node(t, "Curve to Mesh", {"Curve": out(curve), "Profile Curve": out(prof)})
r1 = node(t, "Transform Geometry", {"Geometry": out(rail), "Translation": (0, 0, 0.55)})
r2 = node(t, "Transform Geometry", {"Geometry": out(rail), "Translation": (0, 0, 1.1)})
join = node(t, "Join Geometry")
for g in (posts, c2p_ends, r1, r2):
    t.links.new(out(g), join.inputs[0])
finish(t, gout, set_material(t, out(join), material("Wood", C["brown"], roughness=0.7)))
render_still("fence-curve")
