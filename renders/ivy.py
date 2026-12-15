"""Crawling ivy over a mesh (Suzanne): tips crawl, stick to the surface, branch, leave a trail -> stems + leaves."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

N = 72
reset(frames=(1, N))
camera((0.6, -5.4, 1.6), (0, 0, 0.1), lens=50)
ground(60, (0.03, 0.032, 0.04), z=-1.0)
obj = empty_mesh_object("Ivy")
t, gin, gout = gn(obj)

mk = mesh_object("Target", "monkey"); mk.hide_render = True; mk.hide_viewport = True
oi = node(t, "Object Info", {"Object": mk, "As Instance": False}, transform_space="RELATIVE")
target = out(node(t, "Set Shade Smooth", {"Mesh": out(oi, "Geometry")}))
suz = node(t, "Set Material", {"Geometry": target})
suz.inputs["Material"].default_value = material("Suz", C["grey"], roughness=0.7)

def nattr(name, dt):
    return out(node(t, "Named Attribute", {"Name": name}, data_type=dt))
def store(g, name, val, dt, dom="POINT"):
    return out(node(t, "Store Named Attribute", {"Geometry": g, "Name": name, "Value": val}, data_type=dt, domain=dom))
def snap(tgt, p):
    pr = node(t, "Geometry Proximity", {"Geometry": tgt, "Sample Position": p}, target_element="FACES")
    n = node(t, "Sample Nearest Surface", {"Mesh": tgt, "Value": out(node(t, "Normal")), "Sample Position": out(pr, "Position")}, data_type="FLOAT_VECTOR")
    return out(pr, "Position"), out(n, "Value")

# start tips: a few points on the surface
dist = node(t, "Distribute Points on Faces", {"Mesh": out(suz), "Density": 1.0, "Seed": 5})
idx = out(node(t, "Index"))
rd = node(t, "Random Value", {"Min": (-1, -1, -1), "Max": (1, 1, 1), "Seed": 3}, data_type="FLOAT_VECTOR")
tips0 = store(store(out(dist, "Points"), "sid", fmath(t, "ADD", idx, 1), "INT"), "dir", out(rd), "FLOAT_VECTOR")
tips0 = store(tips0, "nrm", out(dist, "Normal"), "FLOAT_VECTOR")

si, so = zone(t, "Simulation")
so.state_items.new("GEOMETRY", "Trail")
link(t, tips0, si.inputs["Geometry"])
link(t, tips0, si.inputs["Trail"])
tips, trail = si.outputs["Geometry"], si.outputs["Trail"]
frame = out(node(t, "Scene Time"), "Frame")

# 1. move forward and stick to the surface
pos = out(node(t, "Position"))
p1 = vmath(t, "ADD", pos, vmath(t, "SCALE", nattr("dir", "FLOAT_VECTOR"), scale=0.055))
sp, sn = snap(out(suz), p1)
moved = node(t, "Set Position", {"Geometry": tips, "Position": vmath(t, "ADD", sp, vmath(t, "SCALE", sn, scale=0.015))})
# 2. new direction: travelled direction, flattened to the surface, with a random wiggle
trav = vmath(t, "NORMALIZE", vmath(t, "SUBTRACT", sp, pos))
tang = vmath(t, "NORMALIZE", vmath(t, "SUBTRACT", trav, vmath(t, "SCALE", sn, scale=vmath(t, "DOT_PRODUCT", trav, sn))))
wig = node(t, "Random Value", {"Min": -0.45, "Max": 0.45, "ID": nattr("sid", "INT"), "Seed": frame}, data_type="FLOAT")
rot = node(t, "Vector Rotate", {"Vector": tang, "Axis": sn, "Angle": out(wig)}, rotation_type="AXIS_ANGLE")
g = store(out(moved), "dir", out(rot), "FLOAT_VECTOR")
g = store(g, "nrm", sn, "FLOAT_VECTOR")
# 3. branch: rare random duplicate with a new id and a turned direction
coin = node(t, "Random Value", {"Probability": 0.02, "ID": nattr("sid", "INT"), "Seed": fmath(t, "ADD", frame, 500)}, data_type="BOOLEAN")
nid = node(t, "Random Value", {"Min": 100, "Max": 100000, "ID": nattr("sid", "INT"), "Seed": fmath(t, "ADD", frame, 900)}, data_type="INT")
sgn = fmath(t, "SIGN", out(wig))
turn = node(t, "Vector Rotate", {"Vector": nattr("dir", "FLOAT_VECTOR"), "Axis": nattr("nrm", "FLOAT_VECTOR"), "Angle": fmath(t, "MULTIPLY", sgn, 1.1)}, rotation_type="AXIS_ANGLE")
br = out(node(t, "Delete Geometry", {"Geometry": g, "Selection": out(node(t, "Boolean Math", {0: out(coin, "Value")}, operation="NOT"))}))
br = store(store(br, "sid", out(nid, "Value"), "INT"), "dir", out(turn), "FLOAT_VECTOR")
newtips = out(node(t, "Join Geometry", {"Geometry": g}))
link(t, br, newtips.node.inputs[0])
link(t, newtips, so.inputs["Geometry"])
tj = node(t, "Join Geometry", {"Geometry": trail})
link(t, newtips, tj.inputs[0])
link(t, out(tj), so.inputs["Trail"])

# stems + leaves from the trail
tr = so.outputs["Trail"]
curves = node(t, "Points to Curves", {"Points": tr, "Curve Group ID": nattr("sid", "INT")})
stems = node(t, "Curve to Mesh", {"Curve": out(curves), "Profile Curve": out(node(t, "Curve Circle", {"Radius": 0.02, "Resolution": 6}))})
stems = set_material(t, out(stems), material("Stem", (0.10, 0.06, 0.025), roughness=0.8))
leaf = node(t, "UV Sphere", {"Radius": 1.0, "Segments": 8, "Rings": 4})
leaf = node(t, "Transform Geometry", {"Geometry": out(leaf, "Mesh"), "Scale": (0.15, 0.09, 0.012), "Translation": (0.08, 0, 0)})
leaf = set_material(t, out(leaf), material("Leaf", C["green"], roughness=0.6))
rr = node(t, "Random Value", {"Min": 0.0, "Max": 6.28, "Seed": 4}, data_type="FLOAT")
ali = node(t, "Align Rotation to Vector", {"Vector": nattr("nrm", "FLOAT_VECTOR")})
spin = node(t, "Rotate Rotation", {"Rotation": out(ali), "Rotate By": node(t, "Euler to Rotation", {"Euler": xyz(t, 0, 0, out(rr))}).outputs[0]}, rotation_space="LOCAL")
pick = node(t, "Random Value", {"Probability": 0.25, "Seed": 6}, data_type="BOOLEAN")
rs = node(t, "Random Value", {"Min": 0.7, "Max": 1.5, "Seed": 8}, data_type="FLOAT")
leaves = node(t, "Instance on Points", {"Points": tr, "Selection": out(pick, "Value"), "Instance": leaf, "Rotation": out(spin),
              "Scale": xyz(t, out(rs), out(rs), out(rs))})

j = node(t, "Join Geometry")
for x in (out(suz), stems, out(leaves)):
    link(t, x, j.inputs[0])
finish(t, gout, out(j))
for f in range(1, N + 1):  # pre-step so the simulation cache is built in order
    bpy.context.scene.frame_set(f)
bpy.context.scene.frame_set(1)
render_anim("ivy")
