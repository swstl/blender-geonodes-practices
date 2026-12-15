"""Game of Life: 64x64 grid points with a boolean 'alive' state in a Simulation Zone; live cells become raised cubes."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

N, W = 96, 64
reset(frames=(1, N))
bpy.context.scene.eevee.taa_render_samples = 16
camera((0, -46, 66), (0, 0, -2), lens=28)

obj = empty_mesh_object("Life")
t, gin, gout = gn(obj)

grid = node(t, "Grid", {"Size X": W - 1.0, "Size Y": W - 1.0, "Vertices X": W, "Vertices Y": W})
rnd = out(node(t, "Random Value", {"Probability": 0.3, "Seed": 5}, data_type="BOOLEAN"))
start = node(t, "Store Named Attribute", {"Geometry": out(grid, "Mesh"), "Name": "alive", "Value": rnd}, data_type="BOOLEAN", domain="POINT")

si, so = zone(t, "Simulation")
link(t, out(start), si.inputs["Geometry"])
alive = out(node(t, "Named Attribute", {"Name": "alive"}, data_type="BOOLEAN"), "Attribute")
idx = out(node(t, "Index"))
x = fmath(t, "FLOORED_MODULO", idx, float(W))
y = fmath(t, "FLOOR", fmath(t, "DIVIDE", idx, float(W)))
total = None
for dx in (-1, 0, 1):
    for dy in (-1, 0, 1):
        if dx == dy == 0:
            continue
        nx = fmath(t, "FLOORED_MODULO", fmath(t, "ADD", x, float(dx)), float(W))  # wrap at the edges
        ny = fmath(t, "FLOORED_MODULO", fmath(t, "ADD", y, float(dy)), float(W))
        nb = out(node(t, "Evaluate at Index", {"Value": alive, "Index": fmath(t, "ADD", fmath(t, "MULTIPLY", ny, float(W)), nx)}, data_type="FLOAT", domain="POINT"), "Value")
        total = nb if total is None else fmath(t, "ADD", total, nb)
three = out(node(t, "Compare", {"A": total, "B": 3.0}, data_type="FLOAT", operation="EQUAL", mode="ELEMENT"))
two = out(node(t, "Compare", {"A": total, "B": 2.0}, data_type="FLOAT", operation="EQUAL"))
keep = out(node(t, "Boolean Math", {0: alive, 1: two}, operation="AND"))
nxt = out(node(t, "Boolean Math", {0: three, 1: keep}, operation="OR"))
frame = out(node(t, "Scene Time"), "Frame")
tick = out(node(t, "Compare", {"A": fmath(t, "FLOORED_MODULO", frame, 2.0), "B": 0.5}, data_type="FLOAT", operation="LESS_THAN"))
val = out(node(t, "Switch", {"Switch": tick, "False": alive, "True": nxt}, input_type="BOOLEAN"))
g = node(t, "Store Named Attribute", {"Geometry": out(si, "Geometry"), "Name": "alive", "Value": val}, data_type="BOOLEAN", domain="POINT")
link(t, out(g), so.inputs["Geometry"])

# raised cubes on live cells + a dark board
alive2 = out(node(t, "Named Attribute", {"Name": "alive"}, data_type="BOOLEAN"), "Attribute")
cube = node(t, "Cube", {"Size": (0.86, 0.86, 0.7)})
cube = node(t, "Transform Geometry", {"Geometry": out(cube, "Mesh"), "Translation": (0, 0, 0.35)})
inst = node(t, "Instance on Points", {"Points": out(so, "Geometry"), "Selection": alive2, "Instance": out(cube)})
inst = set_material(t, out(inst), material("Cell", C["orange"], roughness=0.35, emission=0.15))
board = node(t, "Grid", {"Size X": W + 0.5, "Size Y": W + 0.5, "Vertices X": 2, "Vertices Y": 2})
board = set_material(t, out(board, "Mesh"), material("Board", (0.07, 0.08, 0.10), roughness=0.9))
fin = node(t, "Join Geometry")
link(t, inst, fin.inputs[0])
link(t, out(board, "Mesh") if False else board, fin.inputs[0])
finish(t, gout, out(fin))

sc = bpy.context.scene
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f)
sc.frame_set(sc.frame_start)
render_anim("game-of-life")
