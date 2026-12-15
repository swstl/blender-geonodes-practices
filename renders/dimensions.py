"""Measurement lines + live text labels from the bounding box of a box."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
reset(frames=(1, 1))
camera((5.2, -6.2, 3.6), (0.2, 0, 0.6), lens=42)
ground(40)
obj = empty_mesh_object("Dims")
t, gin, gout = gn(obj)
H = math.pi / 2
body = node(t, "Cube", {"Size": (2.4, 1.4, 1.0)})
body_t = node(t, "Transform Geometry", {"Geometry": out(body), "Translation": (0, 0, 0.5)})
bb = node(t, "Bounding Box", {"Geometry": out(body_t)})
mn, mx = out(bb, "Min"), out(bb, "Max")
size = vmath(t, "SUBTRACT", mx, mn)
sx = node(t, "Separate XYZ", {"Vector": size})
S3 = [out(sx, "X"), out(sx, "Y"), out(sx, "Z")]
mnx = node(t, "Separate XYZ", {"Vector": mn}); mxx = node(t, "Separate XYZ", {"Vector": mx})
mat_line = material("Line", C["yellow"], 0.4, emission=0.6)
parts = [set_material(t, out(body_t), material("Body", C["teal"], 0.5))]
OFF = 0.6
def comp(s, k): return out(s, k)
def dim(a, b, length, axis, label_rot):
    """a, b: vector sockets. axis 0/1/2 = X/Y/Z. Adds line, two arrowheads, label."""
    line = node(t, "Curve Line", {"Start": a, "End": b})
    prof = node(t, "Curve Circle", {"Radius": 0.025, "Resolution": 8})
    m = node(t, "Curve to Mesh", {"Curve": out(line), "Profile Curve": out(prof, "Curve")})
    rots = [((0, H, 0), (0, -H, 0)), ((-H, 0, 0), (H, 0, 0)), ((0, 0, 0), (math.pi, 0, 0))][axis]
    cone = node(t, "Cone", {"Radius Bottom": 0.09, "Depth": 0.25, "Vertices": 12})
    ca = node(t, "Transform Geometry", {"Geometry": out(cone, "Mesh"), "Rotation": rots[1]})  # at a: points toward -axis
    cb = node(t, "Transform Geometry", {"Geometry": out(cone, "Mesh"), "Rotation": rots[0]})  # at b: points +axis
    for c, p in ((ca, a), (cb, b)):
        parts.append(set_material(t, out(node(t, "Transform Geometry", {"Geometry": out(c), "Translation": p})), mat_line))
    parts.append(set_material(t, out(m), mat_line))
    # label: Value to String (2 decimals) + " m"
    vs = node(t, "Value to String", {"Value": length, "Decimals": 2})
    suffix = node(t, "String"); suffix.string = " m"
    js = node(t, "Join Strings")
    link(t, out(suffix), js.inputs[1]); link(t, out(vs, "String"), js.inputs[1])
    txt = node(t, "String to Curves", {"String": out(js), "Size": 0.4, "Align X": "Center", "Align Y": "Bottom Baseline"})
    fill = node(t, "Fill Curve", {"Curve": out(txt, "Curve Instances")})
    mid = vmath(t, "SCALE", vmath(t, "ADD", a, b), scale=0.5)
    lab = node(t, "Transform Geometry", {"Geometry": out(fill), "Rotation": label_rot, "Translation": vmath(t, "ADD", mid, (0, 0, 0.12))})
    parts.append(set_material(t, out(lab), material("Text", C["white"], 0.4, emission=0.5)))
# width (X), in front of the box, on the floor side
y0 = fmath(t, "SUBTRACT", out(mnx, "Y"), OFF)
dim(xyz(t, out(mnx, "X"), y0, out(mnx, "Z")), xyz(t, out(mxx, "X"), y0, out(mnx, "Z")), S3[0], 0, (H, 0, 0))
# depth (Y), right side
x1 = fmath(t, "ADD", out(mxx, "X"), OFF)
dim(xyz(t, x1, out(mnx, "Y"), out(mnx, "Z")), xyz(t, x1, out(mxx, "Y"), out(mnx, "Z")), S3[1], 1, (H, 0, H))
# height (Z), front-left corner
x2 = fmath(t, "SUBTRACT", out(mnx, "X"), OFF)
dim(xyz(t, x2, out(mnx, "Y"), out(mnx, "Z")), xyz(t, x2, out(mnx, "Y"), out(mxx, "Z")), S3[2], 2, (H, 0, 0))
join = node(t, "Join Geometry")
for p in parts: link(t, p, join.inputs[0])
finish(t, gout, out(join))
render_still("dimensions")
