"""Spreading infection: 'infected' diffuses over a sphere with Blur Attribute in a Simulation Zone; infected surface bulges."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

N = 96
reset(frames=(1, N))
bpy.context.scene.eevee.taa_render_samples = 24
camera((0, -9.5, 1.6), (0, 0, 0), lens=45)
ground(size=300, z=-1.75)

obj = empty_mesh_object("Infection")
t, gin, gout = gn(obj)

sphere = node(t, "Ico Sphere", {"Radius": 1.5, "Subdivisions": 6})
sphere = node(t, "Set Shade Smooth", {"Mesh": out(sphere, "Mesh")})
pos = out(node(t, "Position"))
near = fmath(t, "LESS_THAN", out(node(t, "Vector Math", {0: pos, 1: (0.0, -1.5, 0.35)}, operation="DISTANCE"), "Value"), 0.3)
start = node(t, "Store Named Attribute", {"Geometry": out(sphere), "Name": "infected", "Value": near}, data_type="FLOAT", domain="POINT")

si, so = zone(t, "Simulation")
link(t, out(start), si.inputs["Geometry"])
inf = out(node(t, "Named Attribute", {"Name": "infected"}, data_type="FLOAT"), "Attribute")
blur = out(node(t, "Blur Attribute", {"Value": inf, "Iterations": 1}, data_type="FLOAT"), "Value")
nz = out(node(t, "Noise Texture", {"Vector": vmath(t, "SCALE", pos, scale=1.3), "Scale": 1.0, "Detail": 3.0}), "Factor")
gain = out(node(t, "Map Range", {"Value": nz, "From Min": 0.3, "From Max": 0.7, "To Min": 0.95, "To Max": 1.3}, data_type="FLOAT", clamp=True), "Result")
new = fmath(t, "MINIMUM", fmath(t, "MULTIPLY", blur, gain), 1.0)
val = fmath(t, "MAXIMUM", inf, new)  # never un-infect
g = node(t, "Store Named Attribute", {"Geometry": out(si, "Geometry"), "Name": "infected", "Value": val}, data_type="FLOAT", domain="POINT")
link(t, out(g), so.inputs["Geometry"])

# bulge along the normal, colour by the same value
inf2 = out(node(t, "Named Attribute", {"Name": "infected"}, data_type="FLOAT"), "Attribute")
nrm = out(node(t, "Normal"))
disp = vmath(t, "SCALE", nrm, scale=fmath(t, "MULTIPLY", inf2, 0.22))
res = node(t, "Set Position", {"Geometry": out(so, "Geometry"), "Offset": disp})
mat = attr_material("Skin", "infected", [(0.0, C["white"]), (0.4, C["yellow"]), (0.7, C["orange"]), (1.0, C["red"])], roughness=0.45)
finish(t, gout, set_material(t, out(res), mat))

sc = bpy.context.scene
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f)
sc.frame_set(sc.frame_start)
render_anim("infection")
