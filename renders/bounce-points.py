"""Bouncing balls: points fall with gravity in a Simulation Zone and bounce on the floor, losing energy."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

N = 96
reset(frames=(1, N))
camera((0, -12.5, 3.0), (0, 0, 1.9), lens=38)
ground(size=300)

R = 0.32  # ball radius
BOUNCE = 0.7

obj = empty_mesh_object("Balls")
t, gin, gout = gn(obj)

# before the zone: points at random positions/heights, velocity = 0
pts = node(t, "Points", {"Count": 16, "Radius": R})
rnd = node(t, "Random Value", {"Min": (-4.5, -1.5, 1.2), "Max": (4.5, 3.0, 4.2), "Seed": 11}, data_type="FLOAT_VECTOR")
placed = node(t, "Set Position", {"Geometry": out(pts), "Position": out(rnd)})
vel0 = node(t, "Store Named Attribute", {"Geometry": out(placed), "Name": "velocity", "Value": (0.0, 0.0, 0.0)},
            data_type="FLOAT_VECTOR", domain="POINT")

si, so = zone(t, "Simulation")
link(t, out(vel0), si.inputs["Geometry"])
dt = out(si, "Delta Time")

# velocity += g * dt
vel = out(node(t, "Named Attribute", {"Name": "velocity"}, data_type="FLOAT_VECTOR"), "Attribute")
v1 = vmath(t, "ADD", vel, vmath(t, "SCALE", (0.0, 0.0, -9.81), scale=dt))
s1 = node(t, "Store Named Attribute", {"Geometry": out(si, "Geometry"), "Name": "velocity", "Value": v1},
          data_type="FLOAT_VECTOR", domain="POINT")
# position += velocity * dt
vel_b = out(node(t, "Named Attribute", {"Name": "velocity"}, data_type="FLOAT_VECTOR"), "Attribute")
moved = node(t, "Set Position", {"Geometry": out(s1), "Offset": vmath(t, "SCALE", vel_b, scale=dt)})

# floor: if Z < radius -> Z = radius, velocity Z = -velocity Z * bounce
pos = node(t, "Separate XYZ", {"Vector": out(node(t, "Position"))})
below = out(node(t, "Compare", {"A": out(pos, "Z"), "B": R}, data_type="FLOAT", operation="LESS_THAN"))
vel_now = out(node(t, "Named Attribute", {"Name": "velocity"}, data_type="FLOAT_VECTOR"), "Attribute")
vel_c = node(t, "Separate XYZ", {"Vector": vel_now})
bounced = xyz(t, out(vel_c, "X"), out(vel_c, "Y"), fmath(t, "MULTIPLY", out(vel_c, "Z"), -BOUNCE))
vsw = node(t, "Switch", {"Switch": below, "False": vel_now, "True": bounced}, input_type="VECTOR")
s2 = node(t, "Store Named Attribute", {"Geometry": out(moved), "Name": "velocity", "Value": out(vsw)},
          data_type="FLOAT_VECTOR", domain="POINT")
psw = node(t, "Switch", {"Switch": below, "False": out(node(t, "Position")), "True": xyz(t, out(pos, "X"), out(pos, "Y"), R)},
           input_type="VECTOR")
floor = node(t, "Set Position", {"Geometry": out(s2), "Position": out(psw)})
link(t, out(floor), so.inputs["Geometry"])

# after the zone: a ball on every point, random palette color per ball
ball = node(t, "Set Shade Smooth", {"Mesh": out(node(t, "UV Sphere", {"Segments": 32, "Rings": 16, "Radius": R}))})
inst = node(t, "Instance on Points", {"Points": out(so, "Geometry"), "Instance": out(ball)})
col = node(t, "Store Named Attribute", {"Geometry": out(inst), "Name": "c",
                                        "Value": out(node(t, "Random Value", {"Min": 0.0, "Max": 1.0, "Seed": 3}))},
           data_type="FLOAT", domain="INSTANCE")
mat = attr_material("Balls", "c", [(0.0, C["orange"]), (0.25, C["teal"]), (0.5, C["yellow"]), (0.75, C["blue"]), (1.0, C["red"])],
                    roughness=0.3, attr_type="INSTANCER")
mat.node_tree.nodes["Color Ramp"].color_ramp.interpolation = "CONSTANT"
finish(t, gout, set_material(t, out(col), mat))

# common.render_anim's animation render does not advance Simulation Zones on its own:
# step through the frames first so the simulation cache is filled, then render.
sc = bpy.context.scene
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f)
sc.frame_set(sc.frame_start)
render_anim("bounce-points")
