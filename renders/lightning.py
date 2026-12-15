"""Lightning bolt: random-cost shortest paths on a jittered upright grid."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

s = reset()
s.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.3
camera((0, -13, 3.0), (0, 0, 3.0), lens=45)
ground(z=0.0)
for o in bpy.data.objects:  # dim the studio lights, the bolt is the light source
    if o.type == "LIGHT":
        o.data.energy *= 0.25
pl = bpy.data.lights.new("Glow", "POINT")
pl.energy, pl.color = 150, (0.5, 0.6, 1.0)
po = bpy.data.objects.new("Glow", pl)
po.location = (0, -2, 1.5)
s.collection.objects.link(po)

obj = empty_mesh_object("Bolt")
t, gin, gout = gn(obj)
NX, NY = 25, 41
grid = node(t, "Grid", {"Size X": 3, "Size Y": 6, "Vertices X": NX, "Vertices Y": NY})
upright = out(node(t, "Transform Geometry", {"Geometry": out(grid), "Rotation": (1.5708, 0, 0), "Translation": (0, 0, 3)}))
noise = node(t, "Noise Texture", {"Scale": 3.0}, noise_dimensions="3D")
off = vmath(t, "SUBTRACT", out(noise, "Color"), (0.5, 0.5, 0.5))
mesh = out(node(t, "Set Position", {"Geometry": upright, "Offset": vmath(t, "MULTIPLY", off, (0.3, 0.0, 0.3))}))

idx = out(node(t, "Index"))
cost = out(node(t, "Random Value", {"Min": 0.05, "Max": 1.0, "Seed": 7}, data_type="FLOAT"))
ev = node(t, "Edge Vertices")
d = vmath(t, "SUBTRACT", out(ev, "Position 1"), out(ev, "Position 2"))
dx = fmath(t, "ABSOLUTE", out(node(t, "Separate XYZ", {"Vector": d}), "X"))
dz = fmath(t, "ABSOLUTE", out(node(t, "Separate XYZ", {"Vector": d}), "Z"))
horiz = fmath(t, "GREATER_THAN", dx, dz)  # sideways edges cost more, so the bolt falls mostly downward
cost = fmath(t, "ADD", cost, fmath(t, "MULTIPLY", horiz, 0.9))
end = node(t, "Compare", {"A": idx, "B": 12 * NY}, data_type="INT", operation="EQUAL")
sp = node(t, "Shortest Edge Paths", {"End Vertex": out(end), "Edge Cost": cost})
nxt = out(sp, "Next Vertex Index")

def bolt(start, radius):
    c = node(t, "Edge Paths to Curves", {"Mesh": mesh, "Start Vertices": start, "Next Vertex Index": nxt})
    return out(node(t, "Curve to Mesh", {"Curve": out(c), "Profile Curve": out(node(t, "Curve Circle", {"Resolution": 6, "Radius": radius}), "Curve")}))

top = node(t, "Compare", {"A": idx, "B": 12 * NY + NY - 1}, data_type="INT", operation="EQUAL")
z = out(node(t, "Separate XYZ", {"Vector": out(node(t, "Position"))}), "Z")
side = node(t, "Random Value", {"Probability": 0.004, "Seed": 3}, data_type="BOOLEAN")
high = fmath(t, "GREATER_THAN", z, 1.2)
bs = fmath(t, "MULTIPLY", out(side, "Value"), high)
main = bolt(out(top), 0.06)
branches = bolt(fmath(t, "GREATER_THAN", bs, 0.5), 0.03)
jn = node(t, "Join Geometry")
link(t, main, jn.inputs[0]); link(t, branches, jn.inputs[0])
joined = out(jn)
mat = material("Bolt", (0.6, 0.75, 1.0), emission=12.0)
finish(t, gout, set_material(t, joined, mat))
render_still("lightning")
