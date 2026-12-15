"""Voronoi fracture: a cube is cut into convex cells with per-cell SDFs, the chunks fly apart and tumble."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

N, A, BURST = 72, 1.2, 12         # frames, cube half size, frame the cube breaks
DEBUG = os.environ.get("DEBUG") == "1"
reset(frames=(1, N))
bpy.context.scene.eevee.taa_render_samples = 24
camera((8.5, -10.5, 5.0), (0, 0, 0.8), lens=40)
ground(size=80, color=(0.05, 0.055, 0.065))

obj = empty_mesh_object("Fracture")
t, gin, gout = gn(obj)

# 1) cell centres: random points inside the cube's volume
cube = node(t, "Cube", {"Size": (2 * A, 2 * A, 2 * A)})
solid = node(t, "Transform Geometry", {"Geometry": out(cube, "Mesh"), "Translation": (0, 0, A)})
vol = node(t, "Mesh to Volume", {"Mesh": out(solid), "Density": 1.0, "Resolution Mode": "Size", "Voxel Size": 0.12, "Interior Band Width": 1.5})
cells = node(t, "Distribute Points in Volume", {"Volume": out(vol), "Density": float(os.environ.get("DENS", "5.0")), "Seed": int(os.environ.get("SEED", "3"))})
cpts = out(cells, "Points")

# 2) one chunk per cell
zi, zo = zone(t, "For Each Geometry Element")
zo.domain = "POINT"
zo.input_items.new("VECTOR", "C")
zo.generation_items.new("GEOMETRY", "Chunk")
link(t, cpts, zi.inputs["Geometry"])
link(t, out(node(t, "Position")), zi.inputs["C"])
c = out(zi, "C")
idx = out(zi, "Index")

others = node(t, "Delete Geometry", {"Geometry": cpts, "Selection": out(node(t, "Compare", {"A": out(node(t, "Index")), "B": idx}, data_type="INT", operation="EQUAL"))})
pos = out(node(t, "Position"))
d_own = vmath(t, "DISTANCE", pos, c)
d_other = out(node(t, "Geometry Proximity", {"Geometry": out(others), "Sample Position": pos}, target_element="POINTS"), "Distance")
cell_sdf = fmath(t, "SUBTRACT", d_own, d_other)                       # < 0 where this centre is the nearest one
p = node(t, "Separate XYZ", {"Vector": fmath and vmath(t, "SUBTRACT", pos, (0, 0, A))})
box = fmath(t, "SUBTRACT", fmath(t, "MAXIMUM", fmath(t, "MAXIMUM", fmath(t, "ABSOLUTE", out(p, "X")), fmath(t, "ABSOLUTE", out(p, "Y"))), fmath(t, "ABSOLUTE", out(p, "Z"))), A)
density = fmath(t, "MAXIMUM", cell_sdf, box)                          # intersection of cell and cube
vc = node(t, "Volume Cube", {"Density": density, "Min": (-A - 0.15, -A - 0.15, -0.15), "Max": (A + 0.15, A + 0.15, 2 * A + 0.15),
                              "Resolution X": 44, "Resolution Y": 44, "Resolution Z": 44})
grid = out(node(t, "Get Named Grid", {"Volume": out(vc), "Name": "density"}, data_type="FLOAT"), "Grid")
chunk = node(t, "Grid to Mesh", {"Grid": grid, "Threshold": 0.0})
chunk_m = out(chunk, "Mesh")
# inner (cut) faces: face centre not on the cube's surface
q = node(t, "Separate XYZ", {"Vector": vmath(t, "SUBTRACT", out(node(t, "Position")), (0, 0, A))})
m = fmath(t, "MAXIMUM", fmath(t, "MAXIMUM", fmath(t, "ABSOLUTE", out(q, "X")), fmath(t, "ABSOLUTE", out(q, "Y"))), fmath(t, "ABSOLUTE", out(q, "Z")))
inner = out(node(t, "Compare", {"A": m, "B": A - 0.04}, data_type="FLOAT", operation="LESS_THAN"))
outer_mat = material("Outer", C["orange"], 0.45)
inner_mat = material("Inner", C["white"], 0.8)
chunk_m = set_material(t, chunk_m, outer_mat)
chunk_m = set_material(t, chunk_m, inner_mat, selection=inner)

# 3) motion: outward burst, gravity, drag, tumble; closed form in time
tt = fmath(t, "DIVIDE", fmath(t, "MAXIMUM", fmath(t, "SUBTRACT", out(node(t, "Scene Time"), "Frame"), BURST), 0.0), 24.0)
rel = vmath(t, "SUBTRACT", c, (0, 0, A))
dir_ = out(node(t, "Vector Math", {0: rel}, operation="NORMALIZE"))
sp = fmath(t, "DIVIDE", fmath(t, "SUBTRACT", 1.0, fmath(t, "POWER", 2.718, fmath(t, "MULTIPLY", tt, -1.8))), 1.8)   # drag integral
hor = vmath(t, "SCALE", dir_, scale=fmath(t, "MULTIPLY", sp, 4.2))
jr = out(node(t, "Random Value", {"Min": (-1, -1, -1), "Max": (1, 1, 1), "ID": idx, "Seed": 4}, data_type="FLOAT_VECTOR"), "Value")
fall = fmath(t, "SUBTRACT", fmath(t, "MULTIPLY", sp, 3.6), fmath(t, "MULTIPLY", fmath(t, "MULTIPLY", tt, tt), 4.9))
cz = out(node(t, "Separate XYZ", {"Vector": c}), "Z")
dz = fmath(t, "SUBTRACT", fmath(t, "MAXIMUM", fmath(t, "ADD", cz, fall), 0.45), cz)  # rest on the ground
off = vmath(t, "ADD", xyz(t, out(node(t, "Separate XYZ", {"Vector": hor}), "X"), out(node(t, "Separate XYZ", {"Vector": hor}), "Y"), dz), vmath(t, "SCALE", jr, scale=fmath(t, "MULTIPLY", sp, 0.3)))
spin = vmath(t, "SCALE", jr, scale=fmath(t, "MULTIPLY", sp, 3.5))
shrink = fmath(t, "SUBTRACT", 1.0, fmath(t, "MULTIPLY", fmath(t, "MINIMUM", tt, 0.04), 0.0))  # keep full size
a = node(t, "Transform Geometry", {"Geometry": chunk_m, "Translation": vmath(t, "SCALE", c, scale=-1.0)})
a = node(t, "Transform Geometry", {"Geometry": out(a), "Rotation": spin, "Scale": (0.97, 0.97, 0.97)})
a = node(t, "Transform Geometry", {"Geometry": out(a), "Translation": vmath(t, "ADD", c, off)})
link(t, out(a), zo.inputs["Chunk"])
chunks = out(zo, "Chunk")

if DEBUG:
    finish(t, gout, out(node(t, "Points to Vertices", {"Points": cpts})))
    e = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    print("D cells", len(e.vertices)); sys.exit()

finish(t, gout, chunks)
render_anim("fracture")
