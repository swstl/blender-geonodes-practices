"""Snow buildup: flakes fall in a Simulation Zone, Raycast finds the surface below, flakes on upward faces stick."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

N, SPEED = 64, 3.0
reset(frames=(1, N))
bpy.context.scene.eevee.taa_render_samples = 16
camera((0, -10.5, 4.2), (0, 0, 2.0), lens=40)

obj = empty_mesh_object("Snow")
t, gin, gout = gn(obj)

# the object the snow lands on: a little spruce on a ground square
def cone(r, d, z):
    c = node(t, "Cone", {"Radius Bottom": r, "Depth": d, "Vertices": 24})
    return out(node(t, "Transform Geometry", {"Geometry": out(c, "Mesh"), "Translation": (0, 0, z)}))
tree = node(t, "Join Geometry")
for r, d, z in ((1.7, 1.8, 1.5), (1.3, 1.6, 2.5), (0.9, 1.4, 3.4)):
    link(t, cone(r, d, z), tree.inputs[0])
tree = set_material(t, out(tree), material("Needles", C["green"], roughness=0.8))
trunk = node(t, "Cylinder", {"Radius": 0.25, "Depth": 0.8, "Vertices": 12})
trunk = node(t, "Transform Geometry", {"Geometry": out(trunk, "Mesh"), "Translation": (0, 0, 0.4)})
trunk = set_material(t, out(trunk), material("Trunk", C["brown"]))
floor = node(t, "Grid", {"Size X": 7.0, "Size Y": 7.0, "Vertices X": 2, "Vertices Y": 2})
floor = set_material(t, out(floor, "Mesh"), material("Floor", (0.10, 0.11, 0.13), roughness=0.9))
target = node(t, "Join Geometry")
for g in (tree, trunk, floor):
    link(t, g, target.inputs[0])

# initial state: no flakes
si, so = zone(t, "Simulation")
dt = out(si, "Delta Time")

def attr(name, typ="FLOAT"):
    return out(node(t, "Named Attribute", {"Name": name}, data_type=typ), "Attribute")

stuck_f = attr("stuck", "BOOLEAN")
sep = node(t, "Separate Geometry", {"Geometry": out(si, "Geometry"), "Selection": stuck_f}, domain="POINT")
settled, moving = out(sep, "Selection"), out(sep, "Inverted")

pos = out(node(t, "Position"))
step = SPEED * 1.0 / 24
ray = node(t, "Raycast", {"Target Geometry": out(target), "Source Position": pos, "Ray Direction": (0, 0, -1), "Ray Length": step + 0.02})
hit, hitpos, nrm = out(ray, "Is Hit"), out(ray, "Hit Position"), out(ray, "Hit Normal")
up = out(node(t, "Compare", {"A": out(node(t, "Separate XYZ", {"Vector": nrm}), "Z"), "B": 0.5}, data_type="FLOAT", operation="GREATER_THAN"))
land = out(node(t, "Boolean Math", {0: hit, 1: up}, operation="AND"))
slide = out(node(t, "Boolean Math", {0: hit, 1: out(node(t, "Boolean Math", {0: up}, operation="NOT"))}, operation="AND"))
m = node(t, "Store Named Attribute", {"Geometry": moving, "Name": "stuck", "Value": land}, data_type="BOOLEAN", domain="POINT")
m = node(t, "Delete Geometry", {"Geometry": out(m), "Selection": slide})  # flakes that hit steep faces are gone
frame = out(node(t, "Scene Time"), "Frame")
drift = out(node(t, "Random Value", {"Min": (-0.5, -0.5, 0), "Max": (0.5, 0.5, 0), "ID": out(node(t, "ID")), "Seed": 3}, data_type="FLOAT_VECTOR"))
fall = vmath(t, "SCALE", vmath(t, "ADD", drift, (0, 0, -SPEED)), scale=dt)
newpos = out(node(t, "Switch", {"Switch": attr("stuck", "BOOLEAN"), "False": vmath(t, "ADD", pos, fall), "True": hitpos}, input_type="VECTOR"))
m = node(t, "Set Position", {"Geometry": out(m), "Position": newpos})

# spawn new flakes high above, new seed every frame
sky = node(t, "Grid", {"Size X": 4.5, "Size Y": 4.5, "Vertices X": 2, "Vertices Y": 2})
sky = node(t, "Transform Geometry", {"Geometry": out(sky, "Mesh"), "Translation": (0, 0, 5.5)})
new = node(t, "Distribute Points on Faces", {"Mesh": out(sky), "Density": 3.2, "Seed": frame})
new = node(t, "Store Named Attribute", {"Geometry": out(new, "Points"), "Name": "stuck", "Value": False}, data_type="BOOLEAN", domain="POINT")
join = node(t, "Join Geometry")
for g in (settled, out(m), out(new)):
    link(t, g, join.inputs[0])
link(t, out(join), so.inputs["Geometry"])
link(t, gin.outputs[0], si.inputs["Geometry"])

# render: tiny white flakes everywhere, plus the tree
flake = node(t, "Ico Sphere", {"Radius": 0.05, "Subdivisions": 1})
flakes = node(t, "Instance on Points", {"Points": out(so, "Geometry"), "Instance": out(flake, "Mesh")})
flakes = set_material(t, out(flakes), material("Snow", (0.95, 0.96, 1.0), roughness=0.6, emission=0.15))
fin = node(t, "Join Geometry")
link(t, flakes, fin.inputs[0])
link(t, out(target), fin.inputs[0])
finish(t, gout, out(fin))

sc = bpy.context.scene
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f)
sc.frame_set(sc.frame_start)
render_anim("snow")
