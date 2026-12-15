"""Hanging cables between two empties."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

reset()
camera((1.5, -13, 3.2), (0, 0, 2.6), lens=40)
ground(color=(0.07, 0.08, 0.09))
A = empty("PoleA", (-5, 0, 5)); B = empty("PoleB", (5, 0, 5))
for x in (-5, 5):
    p = mesh_object("Pole", "cylinder", radius=0.16, depth=5.4, location=(x, 0, 2.7)); p.data.materials.append(material("Pole", C["grey"], 0.7))
    a = mesh_object("Arm", "cube", location=(x, 0, 5.0)); a.scale = (0.12, 1.1, 0.08); a.data.materials.append(material("Arm", C["grey"], 0.7))

obj = empty_mesh_object("Cables")
t, gin, gout = gn(obj)
cab = material("Cable", C["orange"], 0.35)
ia = node(t, "Object Info", {"Object": A}); ib = node(t, "Object Info", {"Object": B})
parts = []
for k, (y, sag) in enumerate([(-0.9, 1.0), (-0.3, 1.5), (0.3, 1.2), (0.9, 1.8)]):
    off = (0, y, 0)
    line = node(t, "Curve Line", {"Start": vmath(t, "ADD", out(ia, "Location"), off), "End": vmath(t, "ADD", out(ib, "Location"), off)})
    rs = node(t, "Resample Curve", {"Curve": out(line), "Count": 32})
    tt = out(node(t, "Spline Parameter"), "Factor")
    dz = fmath(t, "MULTIPLY", fmath(t, "MULTIPLY", fmath(t, "MULTIPLY", tt, fmath(t, "SUBTRACT", 1.0, tt)), 4.0), -sag)
    sp = node(t, "Set Position", {"Geometry": out(rs), "Offset": xyz(t, z=dz)})
    circ = node(t, "Curve Circle", {"Resolution": 8, "Radius": 0.05})
    parts.append(out(node(t, "Curve to Mesh", {"Curve": out(sp), "Profile Curve": out(circ, "Curve")})))
j = node(t, "Join Geometry")
for p in parts: t.links.new(p, j.inputs[0])
finish(t, gout, set_material(t, out(j), cab))
render_still("cable-sag")
