"""Tile map built cell by cell in a Repeat Zone: each cell stores a 4-bit road mask that must match its left/lower neighbour."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

N = 14
reset()
bpy.context.scene.eevee.taa_render_samples = 48
camera((0, -15, 25), (0, 0, 0), lens=40)
bpy.data.objects["Sun"].data.energy = 2.5

obj = empty_mesh_object("WFC")
t, gin, gout = gn(obj)

# Grid vertices run along Y first: index = x * N + y. Bits: E=1 N=2 W=4 S=8.
grid = node(t, "Grid", {"Size X": N - 1.0, "Size Y": N - 1.0, "Vertices X": N, "Vertices Y": N})
pts = node(t, "Mesh to Points", {"Mesh": out(grid, "Mesh")})
start = node(t, "Store Named Attribute", {"Geometry": out(pts), "Name": "m", "Value": 0}, data_type="INT", domain="POINT")

ri, ro = zone(t, "Repeat")
ri.inputs["Iterations"].default_value = N * N
link(t, out(start), ri.inputs["Geometry"])
idx = out(node(t, "Index"))
it = out(ri, "Iteration")
x = fmath(t, "FLOOR", fmath(t, "DIVIDE", idx, float(N)))
y = fmath(t, "FLOORED_MODULO", idx, float(N))

def mask_at(i):
    return out(node(t, "Evaluate at Index", {"Value": out(node(t, "Named Attribute", {"Name": "m"}, data_type="INT"), "Attribute"), "Index": i}, data_type="INT", domain="POINT"), "Value")

def bit(m, k):  # floor(m / 2^k) mod 2
    return fmath(t, "FLOORED_MODULO", fmath(t, "FLOOR", fmath(t, "DIVIDE", m, float(2 ** k))), 2.0)

def rnd(seed_off):
    r = node(t, "Random Value", {"Probability": 0.42, "ID": idx, "Seed": fmath(t, "ADD", it, seed_off)}, data_type="BOOLEAN")
    return out(r, "Value")

gt = lambda a, b: fmath(t, "GREATER_THAN", a, b)
# forced bits from already-placed neighbours (left cell: index-N, lower cell: index-1), border = no road
w_bit = fmath(t, "MULTIPLY", gt(x, 0.5), bit(mask_at(fmath(t, "SUBTRACT", idx, float(N))), 0))
s_bit = fmath(t, "MULTIPLY", gt(y, 0.5), bit(mask_at(fmath(t, "SUBTRACT", idx, 1.0)), 1))
e_bit = fmath(t, "MULTIPLY", rnd(0), fmath(t, "LESS_THAN", x, N - 1.5))
n_bit = fmath(t, "MULTIPLY", rnd(1000), fmath(t, "LESS_THAN", y, N - 1.5))
mask = fmath(t, "ADD", fmath(t, "ADD", e_bit, fmath(t, "MULTIPLY", n_bit, 2.0)), fmath(t, "ADD", fmath(t, "MULTIPLY", w_bit, 4.0), fmath(t, "MULTIPLY", s_bit, 8.0)))
cur = out(node(t, "Compare", {"A": idx, "B": it}, data_type="INT", operation="EQUAL"))
st = node(t, "Store Named Attribute", {"Geometry": out(ri, "Geometry"), "Name": "m", "Selection": cur, "Value": mask}, data_type="INT", domain="POINT")
link(t, out(st), ro.inputs["Geometry"])
pts = out(ro, "Geometry")

# instances: grass slab everywhere, road hub + 4 arms where the bit is set
m = out(node(t, "Named Attribute", {"Name": "m"}, data_type="INT"), "Attribute")
def piece(size, pos, mat, sel=None):
    c = node(t, "Cube", {"Size": size})
    c = node(t, "Transform Geometry", {"Geometry": out(c, "Mesh"), "Translation": pos})
    g = node(t, "Instance on Points", {"Points": pts, "Instance": out(c)})
    if sel is not None:
        set_input(t, g, "Selection", sel)
    return set_material(t, out(g), mat)

grass = material("Grass", C["green"], roughness=0.8)
road = material("Road", C["white"], roughness=0.5)
has = lambda b: out(node(t, "Compare", {"A": fmath(t, "FLOORED_MODULO", fmath(t, "FLOOR", fmath(t, "DIVIDE", m, float(b))), 2.0), "B": 0.5}, data_type="FLOAT", operation="GREATER_THAN"))
any_ = out(node(t, "Compare", {"A": m, "B": 0}, data_type="INT", operation="GREATER_THAN"))
parts = [
    piece((0.96, 0.96, 0.2), (0, 0, -0.1), grass),
    piece((0.34, 0.34, 0.26), (0, 0, -0.07), road, any_),
    piece((0.5, 0.34, 0.26), (0.25, 0, -0.07), road, has(1)),
    piece((0.34, 0.5, 0.26), (0, 0.25, -0.07), road, has(2)),
    piece((0.5, 0.34, 0.26), (-0.25, 0, -0.07), road, has(4)),
    piece((0.34, 0.5, 0.26), (0, -0.25, -0.07), road, has(8)),
]
fin = node(t, "Join Geometry")
for p in parts:
    link(t, p, fin.inputs[0])
finish(t, gout, out(fin))

render_still("wfc")
