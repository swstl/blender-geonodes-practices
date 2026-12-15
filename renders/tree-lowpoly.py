"""Low-poly tree: tapered trunk, upward branches, noisy leaf blobs at the tips."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

reset()
camera((9.5, -10.5, 5.0), (0, 0, 3.5), lens=36)
ground()
obj = empty_mesh_object("Tree")
t, gin, gout = gn(obj)
H = 5.0
SP = lambda: out(node(t, "Spline Parameter"), "Factor")

def sweep(curve, r0, r1, res=6):
    """Sweep a small circle along the curve, tapering r0 -> r1 through Curve to Mesh's Scale
    (Set Curve Radius had no effect on Curve to Mesh in Blender 5.3.1)."""
    scale = fmath(t, "MULTIPLY_ADD", SP(), r1 - r0, r0)
    c = node(t, "Curve Circle", {"Resolution": res, "Radius": 1.0})
    return out(node(t, "Curve to Mesh", {"Curve": curve, "Profile Curve": out(c, "Curve"), "Scale": scale}))

trunk_curve = node(t, "Curve Line", {"Start": (0, 0, 0), "End": (0, 0, H)})
trunk_rs = node(t, "Resample Curve", {"Curve": out(trunk_curve), "Count": 8})
trunk = sweep(out(trunk_rs), 0.4, 0.08)

# branches start on the upper half of the trunk
pts = node(t, "Curve to Points", {"Curve": out(trunk_rs), "Count": 9}, mode="COUNT")
pz = out(node(t, "Separate XYZ", {"Vector": out(node(t, "Position"))}), "Z")
low = out(node(t, "Compare", {"A": pz, "B": 1.9}, data_type="FLOAT", operation="LESS_THAN"))
up = node(t, "Delete Geometry", {"Geometry": out(pts, "Points"), "Selection": low})
idx = out(node(t, "Index"))
tilt = out(node(t, "Random Value", {"Min": 0.6, "Max": 0.95, "Seed": 1}, data_type="FLOAT"), "Value")
yaw = fmath(t, "MULTIPLY_ADD", idx, 2.4, out(node(t, "Random Value", {"Min": 0.0, "Max": 1.0, "Seed": 2}, data_type="FLOAT"), "Value"))
scl = out(node(t, "Random Value", {"Min": 0.8, "Max": 1.2, "Seed": 3}, data_type="FLOAT"), "Value")
bline = node(t, "Curve Line", {"Start": (0, 0, 0), "End": (0, 0, 2.3)})
bsr = node(t, "Resample Curve", {"Curve": out(bline), "Count": 6})
inst = node(t, "Instance on Points", {"Points": out(up), "Instance": out(bsr), "Rotation": xyz(t, x=tilt, z=yaw), "Scale": xyz(t, scl, scl, scl)})
bcurves = out(node(t, "Realize Instances", {"Geometry": out(inst)}))
bmesh = sweep(bcurves, 0.12, 0.03, 5)

# leaves at the branch tips: keep only the last point of each branch
ends = out(node(t, "Endpoint Selection", {"Start Size": 0, "End Size": 1}), "Selection")
tips = node(t, "Delete Geometry", {"Geometry": bcurves, "Selection": out(node(t, "Boolean Math", {0: ends}, operation="NOT"))}, domain="POINT")
tp = node(t, "Curve to Points", {"Curve": out(tips)}, mode="EVALUATED")
ico = node(t, "Ico Sphere", {"Radius": 0.65, "Subdivisions": 2})
noise = node(t, "Noise Texture", {"Vector": out(node(t, "Position")), "Scale": 2.2, "Detail": 1.0})
bump = node(t, "Set Position", {"Geometry": out(ico, "Mesh"), "Offset": vmath(t, "SCALE", out(node(t, "Normal")), scale=fmath(t, "MULTIPLY", fmath(t, "SUBTRACT", out(noise, "Factor"), 0.5), 0.9))})
rs_ = node(t, "Random Value", {"Min": 0.7, "Max": 1.3, "Seed": 5}, data_type="FLOAT")
li = node(t, "Instance on Points", {"Points": out(tp, "Points"), "Instance": out(bump), "Scale": xyz(t, out(rs_, "Value"), out(rs_, "Value"), out(rs_, "Value"))})
top = node(t, "Instance on Points", {"Points": out(node(t, "Points", {"Count": 1, "Position": (0, 0, H + 0.2)})), "Instance": out(bump), "Scale": (1.3, 1.3, 1.3)})
lj = node(t, "Join Geometry"); t.links.new(out(li), lj.inputs[0]); t.links.new(out(top), lj.inputs[0])
cv = node(t, "Random Value", {"Min": 0.0, "Max": 1.0, "Seed": 8}, data_type="FLOAT")
st = node(t, "Store Named Attribute", {"Geometry": out(lj), "Name": "c", "Value": out(cv, "Value")}, data_type="FLOAT", domain="INSTANCE")
leaves = out(node(t, "Realize Instances", {"Geometry": out(st)}))
leaves = set_material(t, leaves, attr_material("Leaves", "c", [(0, C["green"]), (1, (0.45, 0.62, 0.12))], roughness=0.7))
wood = material("Bark", C["brown"], 0.9)
j = node(t, "Join Geometry")
for g in (set_material(t, trunk, wood), set_material(t, bmesh, wood), leaves): t.links.new(g, j.inputs[0])
finish(t, gout, out(j))
render_still("tree-lowpoly")
