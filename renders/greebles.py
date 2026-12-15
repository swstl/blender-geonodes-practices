"""Sci-fi greebles: random extrudes, inset panels, scattered boxes."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

reset()
camera((7.5, -9.5, 8.0), (0, 0, 0.2), lens=32)
obj = empty_mesh_object("Greebles")
t, gin, gout = gn(obj)
N = 24
grid = node(t, "Grid", {"Size X": 9.6, "Size Y": 6.4, "Vertices X": 13, "Vertices Y": 9})
def rbool(p, seed): return out(node(t, "Random Value", {"Probability": p, "Seed": seed}, data_type="BOOLEAN"), "Value")
def rf(a, b, seed): return out(node(t, "Random Value", {"Min": a, "Max": b, "Seed": seed}, data_type="FLOAT"), "Value")
e0 = node(t, "Extrude Mesh", {"Mesh": out(grid), "Selection": rbool(0.4, 1), "Offset Scale": 0.0, "Individual": True})
s0 = node(t, "Scale Elements", {"Geometry": out(e0, "Mesh"), "Selection": out(e0, "Top"), "Scale": 0.82})
e1 = node(t, "Extrude Mesh", {"Mesh": out(s0), "Selection": out(e0, "Top"), "Offset Scale": rf(0.06, 0.5, 2), "Individual": True})
s1 = node(t, "Scale Elements", {"Geometry": out(e1, "Mesh"), "Selection": out(e1, "Top"), "Scale": 0.7})
e2 = node(t, "Extrude Mesh", {"Mesh": out(s1), "Selection": out(e1, "Top"), "Offset Scale": 0.05, "Individual": True})
# inset panels on some tops, pushed back down
s2 = node(t, "Scale Elements", {"Geometry": out(e2, "Mesh"), "Selection": out(e2, "Top"), "Scale": 0.6})
sel3 = out(node(t, "Boolean Math", {0: out(e2, "Top"), 1: rbool(0.5, 5)}, operation="AND"))
e3 = node(t, "Extrude Mesh", {"Mesh": out(s2), "Selection": sel3, "Offset Scale": -0.1, "Individual": True})
bev = e3  # bevel skipped (see report)
base = set_material(t, out(bev, "Mesh"), material("Hull", (0.26, 0.28, 0.34), 0.4, metallic=0.3))
base = set_material(t, base, material("Accent", C["orange"], 0.4, metallic=0.3), out(e3, "Top"))
# small boxes scattered on upward faces
nz = out(node(t, "Separate XYZ", {"Vector": out(node(t, "Normal"))}), "Z")
up = out(node(t, "Compare", {"A": nz, "B": 0.9}, data_type="FLOAT", operation="GREATER_THAN"))
dist = node(t, "Distribute Points on Faces", {"Mesh": base, "Selection": up, "Density": 5.0, "Seed": 4})
box = node(t, "Cube", {"Size": (0.16, 0.16, 0.12)})
rs = node(t, "Random Value", {"Min": (0.6, 0.6, 0.6), "Max": (2.2, 1.4, 2.5), "Seed": 9}, data_type="FLOAT_VECTOR")
inst = node(t, "Instance on Points", {"Points": out(dist, "Points"), "Instance": out(box, "Mesh"), "Rotation": out(dist, "Rotation"), "Scale": out(rs, "Value")})
bits = set_material(t, out(node(t, "Realize Instances", {"Geometry": out(inst)})), material("Bits", (0.4, 0.42, 0.48), 0.4))
j = node(t, "Join Geometry"); t.links.new(base, j.inputs[0]); t.links.new(bits, j.inputs[0])
finish(t, gout, out(j))
render_still("greebles")
