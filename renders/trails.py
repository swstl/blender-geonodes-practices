"""Motion trails: heads wander on a noise flow; a history geometry in the simulation becomes ribbons via Points to Curves."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

N, L, NH = 96, 36, 6
reset(frames=(1, N))
camera((0, -11, 5), (0, 0, 1.2), lens=40)
ground(size=300, z=-1.2)

obj = empty_mesh_object("Trails")
t, gin, gout = gn(obj)

pts = node(t, "Points", {"Count": NH})
rv = node(t, "Random Value", {"Min": (-3, -2, 0), "Max": (3, 2, 3.5), "Seed": 4}, data_type="FLOAT_VECTOR")
heads0 = node(t, "Set Position", {"Geometry": out(pts), "Position": out(rv)})
heads0 = node(t, "Store Named Attribute", {"Geometry": out(heads0), "Name": "trail", "Value": out(node(t, "Index"))}, data_type="INT", domain="POINT")
heads0 = node(t, "Store Named Attribute", {"Geometry": out(heads0), "Name": "age", "Value": 0.0}, data_type="FLOAT", domain="POINT")

si, so = zone(t, "Simulation")
so.state_items.new("GEOMETRY", "History")
link(t, out(heads0), si.inputs["Geometry"])
dt = out(si, "Delta Time")

def attr(name, typ="FLOAT"):
    return out(node(t, "Named Attribute", {"Name": name}, data_type=typ), "Attribute")

# heads: move along a 4D noise flow, gently pulled to the centre
pos = out(node(t, "Position"))
secs = out(node(t, "Scene Time"), "Seconds")
nz = node(t, "Noise Texture", {"Vector": vmath(t, "SCALE", pos, scale=0.7), "W": fmath(t, "ADD", fmath(t, "MULTIPLY", secs, 0.5), fmath(t, "MULTIPLY", attr("trail", "INT"), 3.7)), "Scale": 1.0}, noise_dimensions="4D")
flow = vmath(t, "SCALE", vmath(t, "SUBTRACT", out(nz, "Color"), (0.5, 0.5, 0.5)), scale=34.0)
flow = vmath(t, "SUBTRACT", flow, vmath(t, "MULTIPLY", pos, (1.2, 1.2, 2.5)))
heads = node(t, "Set Position", {"Geometry": out(si, "Geometry"), "Offset": vmath(t, "SCALE", flow, scale=dt)})

# history: age everything, drop the old, then add the heads at age 0
hist = node(t, "Store Named Attribute", {"Geometry": out(si, "History"), "Name": "age", "Value": fmath(t, "ADD", attr("age"), 1.0)}, data_type="FLOAT", domain="POINT")
old = out(node(t, "Compare", {"A": attr("age"), "B": L}, data_type="FLOAT", operation="GREATER_THAN"))
hist = node(t, "Delete Geometry", {"Geometry": out(hist), "Selection": old})
join = node(t, "Join Geometry")
link(t, out(hist), join.inputs[0])
link(t, out(heads), join.inputs[0])
link(t, out(heads), so.inputs["Geometry"])
link(t, out(join), so.inputs["History"])

# ribbons: one curve per trail id, ordered by -age, radius shrinks with age
hp = node(t, "Set Point Radius", {"Points": out(so, "History"), "Radius": 0.1})
ptc = node(t, "Points to Curves", {"Points": out(hp), "Curve Group ID": attr("trail", "INT"), "Weight": fmath(t, "MULTIPLY", attr("age"), -1.0)})
cur = node(t, "Set Curve Radius", {"Curve": out(ptc), "Radius": fmath(t, "SUBTRACT", 1.0, fmath(t, "DIVIDE", attr("age"), L))})
prof = node(t, "Curve Circle", {"Resolution": 6, "Radius": 1.0})
mesh = node(t, "Curve to Mesh", {"Curve": out(cur), "Profile Curve": out(prof, "Curve"), "Scale": 0.13})
mesh = node(t, "Set Shade Smooth", {"Mesh": out(mesh)})
tcol = fmath(t, "DIVIDE", attr("trail", "INT"), NH - 1.0)
mesh = node(t, "Store Named Attribute", {"Geometry": out(mesh), "Name": "c", "Value": tcol}, data_type="FLOAT", domain="POINT")
stops = [(0.0, C["orange"]), (0.25, C["yellow"]), (0.5, C["teal"]), (0.75, C["blue"]), (1.0, C["purple"])]
mat = attr_material("Trail", "c", stops, roughness=0.3, emission=0.25)

ball = node(t, "Set Shade Smooth", {"Mesh": out(node(t, "UV Sphere", {"Segments": 16, "Rings": 8, "Radius": 0.2}))})
hb = node(t, "Instance on Points", {"Points": out(so, "Geometry"), "Instance": out(ball)})
hb = node(t, "Realize Instances", {"Geometry": out(hb)})
hb = node(t, "Store Named Attribute", {"Geometry": out(hb), "Name": "c", "Value": fmath(t, "DIVIDE", attr("trail", "INT"), NH - 1.0)}, data_type="FLOAT", domain="POINT")
j2 = node(t, "Join Geometry")
link(t, out(mesh), j2.inputs[0])
link(t, out(hb), j2.inputs[0])
finish(t, gout, set_material(t, out(mesh if os.environ.get("NOHEAD") else j2), mat))

sc = bpy.context.scene
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f)
sc.frame_set(sc.frame_start)
render_anim("trails")
