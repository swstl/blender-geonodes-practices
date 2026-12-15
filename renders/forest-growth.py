"""Growing forest: trees (points with age) grow, seed nearby, and die when a bigger neighbour is too close."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

N = 72
reset(frames=(1, N))
camera((10, -12, 9), (0, 0, 0.3), lens=42)
ground(60, (0.035, 0.06, 0.03))
obj = empty_mesh_object("Forest")
t, gin, gout = gn(obj)

def nattr(name, dt="FLOAT"):
    return out(node(t, "Named Attribute", {"Name": name}, data_type=dt))
def store(g, name, val, dt="FLOAT"):
    return out(node(t, "Store Named Attribute", {"Geometry": g, "Name": name, "Value": val}, data_type=dt, domain="POINT"))

grid = node(t, "Grid", {"Size X": 11, "Size Y": 11, "Vertices X": 12, "Vertices Y": 12})
d0 = node(t, "Distribute Points on Faces", {"Mesh": out(grid), "Density": 0.12, "Seed": 7})
age0 = node(t, "Random Value", {"Min": 0, "Max": 45, "Seed": 1}, data_type="FLOAT")
tips0 = store(out(d0, "Points"), "age", out(age0))

si, so = zone(t, "Simulation")
link(t, tips0, si.inputs["Geometry"])
tips = si.outputs["Geometry"]
frame = out(node(t, "Scene Time"), "Frame")

# 1. age and size
g = store(tips, "age", fmath(t, "ADD", nattr("age"), 1))
size = fmath(t, "ADD", 0.1, fmath(t, "MULTIPLY", fmath(t, "MINIMUM", fmath(t, "DIVIDE", nattr("age"), 40), 1), 0.9))
g = store(g, "sz", size)
# 2. seeds from mature trees
coin = node(t, "Random Value", {"Probability": 0.06, "Seed": fmath(t, "ADD", frame, 100)}, data_type="BOOLEAN")
mature = fmath(t, "GREATER_THAN", nattr("age"), 25)
want = fmath(t, "MULTIPLY", mature, out(coin, "Value"))
seeds = out(node(t, "Delete Geometry", {"Geometry": g, "Selection": fmath(t, "SUBTRACT", 1, want)}))
off = node(t, "Random Value", {"Min": (-1.6, -1.6, 0), "Max": (1.6, 1.6, 0), "Seed": fmath(t, "ADD", frame, 300)}, data_type="FLOAT_VECTOR")
seeds = out(node(t, "Set Position", {"Geometry": seeds, "Offset": out(off)}))
seeds = store(seeds, "age", 0.0)
# 3. death: nearest neighbour is bigger and closer than (sizes added) * factor; also leave the clearing
pos = out(node(t, "Position"))
nn = out(node(t, "Index of Nearest"), "Index")
npos = out(node(t, "Evaluate at Index", {"Index": nn, "Value": pos}, data_type="FLOAT_VECTOR", domain="POINT"), "Value")
nsz = out(node(t, "Evaluate at Index", {"Index": nn, "Value": nattr("sz")}, data_type="FLOAT", domain="POINT"), "Value")
close = fmath(t, "LESS_THAN", vmath(t, "DISTANCE", pos, npos), fmath(t, "MULTIPLY", fmath(t, "ADD", nattr("sz"), nsz), 0.4))
bigger = fmath(t, "GREATER_THAN", nsz, nattr("sz"))
outside = fmath(t, "GREATER_THAN", vmath(t, "LENGTH", pos), 5.2)
die = fmath(t, "MAXIMUM", fmath(t, "MULTIPLY", close, bigger), outside)
alive = out(node(t, "Delete Geometry", {"Geometry": g, "Selection": die}))
j = node(t, "Join Geometry", {"Geometry": alive})
link(t, seeds, j.inputs[0])
link(t, out(j), so.inputs["Geometry"])

# render: tree = trunk + cone, scaled by size
pts = so.outputs["Geometry"]
cone = node(t, "Cone", {"Radius Bottom": 0.38, "Depth": 1.1, "Vertices": 8})
crown = set_material(t, node(t, "Transform Geometry", {"Geometry": out(cone, "Mesh"), "Translation": (0, 0, 0.75)}).outputs[0], material("Crown", C["green"], roughness=0.8))
trunk = set_material(t, node(t, "Transform Geometry", {"Geometry": out(node(t, "Cylinder", {"Radius": 0.07, "Depth": 0.4}), "Mesh"), "Translation": (0, 0, 0.2)}).outputs[0], material("Trunk", C["brown"]))
tree = node(t, "Join Geometry"); link(t, crown, tree.inputs[0]); link(t, trunk, tree.inputs[0])
rv = node(t, "Random Value", {"Min": 0, "Max": 6.28, "Seed": 2}, data_type="FLOAT")
sz = nattr("sz")
trees = node(t, "Instance on Points", {"Points": pts, "Instance": out(tree), "Rotation": xyz(t, 0, 0, out(rv)), "Scale": xyz(t, sz, sz, fmath(t, "MULTIPLY", sz, 1.2))})
finish(t, gout, out(trees))
for f in range(1, N + 1):
    bpy.context.scene.frame_set(f)
bpy.context.scene.frame_set(1)
render_anim("forest-growth")
