"""Maze: the shortest-path tree of random edge costs is a spanning tree = a perfect maze."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

reset()
camera((0, -3, 22), (0, 0, 0), lens=36)
ground(z=-0.01)

obj = empty_mesh_object("Maze")
t, gin, gout = gn(obj)
N, SIZE = 21, 10.0
cell = SIZE / (N - 1)
grid = out(node(t, "Grid", {"Size X": SIZE, "Size Y": SIZE, "Vertices X": N, "Vertices Y": N}))

idx = out(node(t, "Index"))
cost = out(node(t, "Random Value", {"Min": 0.1, "Max": 1.0, "Seed": 11}, data_type="FLOAT"))
end = node(t, "Compare", {"A": idx, "B": (N * N) // 2}, data_type="INT", operation="EQUAL")
sp = node(t, "Shortest Edge Paths", {"End Vertex": out(end), "Edge Cost": cost})
curves = out(node(t, "Edge Paths to Curves", {"Mesh": grid, "Start Vertices": True, "Next Vertex Index": out(sp, "Next Vertex Index")}))
prof = out(node(t, "Quadrilateral", {"Width": cell * 0.4, "Height": 0.35}), "Curve")
mesh = out(node(t, "Curve to Mesh", {"Curve": curves, "Profile Curve": prof, "Fill Caps": True}))
mesh = out(node(t, "Merge by Distance", {"Geometry": mesh, "Distance": 0.001}))
mesh = out(node(t, "Transform Geometry", {"Geometry": mesh, "Translation": (0, 0, 0.225)}))
base = out(node(t, "Grid", {"Size X": SIZE + cell * 1.2, "Size Y": SIZE + cell * 1.2, "Vertices X": 2, "Vertices Y": 2}))
base = set_material(t, base, material("Base", C["grey"], roughness=0.8))
walls = set_material(t, mesh, material("Path", C["teal"], roughness=0.45))
jn = node(t, "Join Geometry")
link(t, base, jn.inputs[0]); link(t, walls, jn.inputs[0])
finish(t, gout, out(jn))
render_still("maze")
