"""Spiral staircase: Mesh Line points, rotation from index, central column."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

reset()
camera((12, -15, 8), (0, 0, 3.4), lens=40)
ground()
obj = empty_mesh_object("Stairs")
t, gin, gout = gn(obj)
N, RISE, TURNS = 24, 0.3, 1.5
line = node(t, "Mesh Line", {"Count": N, "Offset": (0, 0, RISE)})
step = node(t, "Cube", {"Size": (1.8, 0.7, 0.14)})
step = node(t, "Transform Geometry", {"Geometry": out(step), "Translation": (1.1, 0, 0)})
ang = fmath(t, "MULTIPLY", out(node(t, "Index")), 2 * math.pi * TURNS / N)
inst = node(t, "Instance on Points", {"Points": out(line), "Instance": out(step), "Rotation": xyz(t, z=ang)})
steps = node(t, "Realize Instances", {"Geometry": out(inst)})
col = node(t, "Cylinder", {"Radius": 0.25, "Depth": N * RISE + 0.6, "Vertices": 32})
col = node(t, "Transform Geometry", {"Geometry": out(col, "Mesh"), "Translation": (0, 0, N * RISE / 2)})
sm = set_material(t, out(steps), material("Step", C["orange"], roughness=0.45))
cm = set_material(t, out(col), material("Column", C["grey"], roughness=0.4, metallic=0.5))
join = node(t, "Join Geometry")
t.links.new(sm, join.inputs[0]); t.links.new(cm, join.inputs[0])
finish(t, gout, out(join))
render_still("spiral-stairs")
