"""Space colonization tree: attraction points fill an egg-shaped crown, nodes grow toward them."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

N_IT = int(os.environ.get("ITER", 55))
STEP, INFL, KILL = 0.2, 1.5, 0.3
reset()
camera((9.5, -11, 4.8), (0, 0, 2.7), lens=40)
ground(40)

obj = empty_mesh_object("Tree")
t, gin, gout = gn(obj)

def store(geo, name, val, dtype, domain="POINT"):
    return out(node(t, "Store Named Attribute", {"Geometry": geo, "Name": name, "Value": val}, data_type=dtype, domain=domain))

def named(name, dtype):
    return out(node(t, "Named Attribute", {"Name": name}, data_type=dtype), "Attribute")

# --- attraction points: egg-shaped volume
sph = node(t, "UV Sphere", {"Radius": 1.0, "Segments": 24, "Rings": 16})
egg = node(t, "Transform Geometry", {"Geometry": out(sph), "Translation": (0, 0, 3.2), "Scale": (1.7, 1.7, 2.05)})
vol = node(t, "Mesh to Volume", {"Mesh": out(egg)})
vol.inputs["Voxel Size"].default_value = 0.12
try: vol.resolution_mode = "VOXEL_SIZE"
except Exception: pass
att0 = node(t, "Distribute Points in Volume", {"Volume": out(vol), "Density": 70.0, "Seed": 3}, )
att0 = out(att0)

# --- trunk: 6 nodes, parent = index-1
trunk = node(t, "Mesh Line", {"Count": 7, "Start Location": (0, 0, 0), "Offset": (0, 0, STEP)})
mp = node(t, "Mesh to Points", {"Mesh": out(trunk), "Radius": 0.05})
idx = node(t, "Index")
tr = store(out(mp), "parent", node(t, "Integer Math", {0: out(idx), 1: 1}, operation="SUBTRACT").outputs[0], "INT")
tr = store(tr, "gen", 0, "INT")

# --- growth loop
ri, ro = zone(t, "Repeat")
ri.inputs["Iterations"].default_value = N_IT
ro.repeat_items.clear()
ro.repeat_items.new("GEOMETRY", "Tree")
ro.repeat_items.new("GEOMETRY", "Attr")
link(t, tr, ri.inputs[1]); link(t, att0, ri.inputs[2])
tree_in, att_in = ri.outputs[1], ri.outputs[2]
pos = out(node(t, "Position"))

near = out(node(t, "Sample Nearest", {"Geometry": tree_in, "Sample Position": pos}))
npos = out(node(t, "Sample Index", {"Geometry": tree_in, "Value": pos, "Index": near}, data_type="FLOAT_VECTOR", domain="POINT"))
dist = out(node(t, "Geometry Proximity", {"Geometry": tree_in, "Sample Position": pos}, target_element="POINTS"), "Distance")
within = out(node(t, "Compare", {"A": dist, "B": INFL}, operation="LESS_THAN"))
grp_a = out(node(t, "Switch", {"Switch": within, "False": -1, "True": near}, input_type="INT"))
dirv = vmath(t, "NORMALIZE", vmath(t, "SUBTRACT", pos, npos))
a = store(att_in, "grp", grp_a, "INT")
a = store(a, "dir", dirv, "FLOAT_VECTOR")
a = store(a, "isa", 1, "INT")
tt = store(tree_in, "grp", out(idx), "INT")
tt = store(tt, "dir", (0, 0, 0), "FLOAT_VECTOR")
tt = store(tt, "isa", 0, "INT")
joined = node(t, "Join Geometry")
link(t, tt, joined.inputs[0]); link(t, a, joined.inputs[0])
avg = out(node(t, "Field Average", {"Value": named("dir", "FLOAT_VECTOR"), "Group ID": named("grp", "INT")}, data_type="FLOAT_VECTOR"), "Mean")
j2 = store(out(joined), "avg", avg, "FLOAT_VECTOR")
treepart = out(node(t, "Delete Geometry", {"Geometry": j2, "Selection": node(t, "Compare", {"A": named("isa", "INT"), "B": 1}, data_type="INT", operation="EQUAL").outputs[0]}))
# keep only nodes that have attractors pulling on them
alen = vmath(t, "LENGTH", named("avg", "FLOAT_VECTOR"))
newp = out(node(t, "Delete Geometry", {"Geometry": treepart, "Selection": node(t, "Compare", {"A": alen, "B": 0.05}, operation="LESS_THAN").outputs[0]}))
newp = out(node(t, "Set Position", {"Geometry": newp, "Offset": vmath(t, "SCALE", vmath(t, "NORMALIZE", named("avg", "FLOAT_VECTOR")), scale=STEP)}))
newp = store(newp, "parent", named("grp", "INT"), "INT")
newp = store(newp, "gen", node(t, "Integer Math", {0: ri.outputs["Iteration"], 1: 1}, operation="ADD").outputs[0], "INT")
newtree = node(t, "Join Geometry")
link(t, tree_in, newtree.inputs[0]); link(t, newp, newtree.inputs[0])
# kill attractors close to any node
kd = out(node(t, "Geometry Proximity", {"Geometry": out(newtree), "Sample Position": pos}, target_element="POINTS"), "Distance")
att_next = out(node(t, "Delete Geometry", {"Geometry": att_in, "Selection": node(t, "Compare", {"A": kd, "B": KILL}, operation="LESS_THAN").outputs[0]}))
link(t, out(newtree), ro.inputs[0]); link(t, att_next, ro.inputs[1])
tree, left = ro.outputs[0], ro.outputs[1]

# --- branches: node -> parent as 2-point curves, radius from age
def rad_of(genf):  # thick old (low gen), thin young
    return fmath(t, "ADD", 0.012, fmath(t, "MULTIPLY", 0.14, fmath(t, "POWER", fmath(t, "SUBTRACT", 1.0, fmath(t, "DIVIDE", genf, float(N_IT + 1))), 4.0)))
gen_float = fmath(t, "ADD", named("gen", "FLOAT"), 0.0)
rad_self = rad_of(gen_float)
# need index/parent in fields after delete: store first
tree2 = store(tree, "cid", out(idx), "INT")
tree2 = store(tree2, "rad", rad_self, "FLOAT")
tree2 = store(tree2, "w", 0.0, "FLOAT")
par_pos = out(node(t, "Sample Index", {"Geometry": tree2, "Value": pos, "Index": named("parent", "INT")}, data_type="FLOAT_VECTOR", domain="POINT"))
par_rad = out(node(t, "Sample Index", {"Geometry": tree2, "Value": named("rad", "FLOAT"), "Index": named("parent", "INT")}, data_type="FLOAT", domain="POINT"))
endpts = out(node(t, "Set Position", {"Geometry": tree2, "Position": par_pos}))
endpts = store(endpts, "w", 1.0, "FLOAT")
endpts = store(endpts, "rad", par_rad, "FLOAT")
allp = node(t, "Join Geometry")
link(t, tree2, allp.inputs[0]); link(t, endpts, allp.inputs[0])
allp2 = out(node(t, "Delete Geometry", {"Geometry": out(allp), "Selection": node(t, "Compare", {"A": named("parent", "INT"), "B": named("cid", "INT")}, data_type="INT", operation="EQUAL").outputs[0]}))
curves = out(node(t, "Points to Curves", {"Points": allp2, "Curve Group ID": named("cid", "INT"), "Weight": named("w", "FLOAT")}))
curves = out(node(t, "Set Curve Radius", {"Curve": curves, "Radius": named("rad", "FLOAT")}))
prof = out(node(t, "Curve Circle", {"Resolution": 6, "Radius": 1.0}))
bark = out(node(t, "Curve to Mesh", {"Curve": curves, "Profile Curve": prof, "Scale": out(node(t, "Radius")) , "Fill Caps": True}))
bark = set_material(t, bark, material("Bark", C["brown"], roughness=0.8))

# --- leaves on young nodes
young = out(node(t, "Compare", {"A": named("gen", "FLOAT"), "B": N_IT * 0.3}, operation="GREATER_THAN"))
leaf = node(t, "Ico Sphere", {"Radius": 0.17, "Subdivisions": 1})
rnd = out(node(t, "Random Value", {"Min": 0.6, "Max": 1.3}, data_type="FLOAT"), "Value")
leaves = out(node(t, "Instance on Points", {"Points": tree, "Selection": young, "Instance": out(leaf), "Scale": xyz(t, rnd, rnd, rnd)}))
leaves = set_material(t, leaves, material("Leaf", C["green"], roughness=0.6))
final = node(t, "Join Geometry")
link(t, bark, final.inputs[0]); link(t, leaves, final.inputs[0])
pv = lambda g: out(node(t, "Points to Vertices", {"Points": g}))
STAGES = {"att": pv(att0), "trunk": pv(tr), "tree": pv(tree), "left": pv(left), "bark": bark, "egg": out(egg)}
finish(t, gout, STAGES[os.environ["STAGE"]] if os.environ.get("STAGE") else out(final))
if os.environ.get("DBG"):
    d = bpy.context.evaluated_depsgraph_get(); e = obj.evaluated_get(d)
    print("DBG mesh", len(e.data.vertices), len(e.data.polygons))
    for w in bpy.context.window_manager.windows: pass
render_still("space-colonization")
