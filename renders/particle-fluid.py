"""Dam break: a 2D slice of PBD water. Density grid (Rasterize Points) -> Grid Gradient -> push particles."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

N, SUB, S = 96, 4, 0.14           # frames, substeps per frame, particle spacing
W, H = 8.0, 4.2                  # box width and height
DEBUG = os.environ.get("DEBUG") == "1"
reset(frames=(1, N))
bpy.context.scene.eevee.taa_render_samples = 24
camera((0, -14, 2.0), (0, 0, 2.05), lens=42)

obj = empty_mesh_object("Fluid")
t, gin, gout = gn(obj)

# start block: a grid in the x-z plane, bottom left
nx, nz = 17, 22
gr = node(t, "Grid", {"Size X": S * (nx - 1), "Size Y": S * (nz - 1), "Vertices X": nx, "Vertices Y": nz})
gp = out(node(t, "Position"))
sx = node(t, "Separate XYZ", {"Vector": gp})
p0 = xyz(t, fmath(t, "ADD", out(sx, "X"), -W / 2 + 0.2 + S * (nx - 1) / 2), 0.0, fmath(t, "ADD", out(sx, "Y"), 0.12 + S * (nz - 1) / 2))
pts = node(t, "Mesh to Points", {"Mesh": out(node(t, "Set Position", {"Geometry": out(gr), "Position": p0})), "Radius": 0.05})
g = node(t, "Store Named Attribute", {"Geometry": out(pts), "Name": "vel", "Value": (0.0, 0.0, 0.0)}, data_type="FLOAT_VECTOR", domain="POINT")
g = node(t, "Store Named Attribute", {"Geometry": out(g), "Name": "old", "Value": (0.0, 0.0, 0.0)}, data_type="FLOAT_VECTOR", domain="POINT")
g = node(t, "Store Named Attribute", {"Geometry": out(g), "Name": "rho", "Value": 0.0}, data_type="FLOAT", domain="POINT")

si, so = zone(t, "Simulation")
link(t, out(g), si.inputs["Geometry"])
h = fmath(t, "DIVIDE", out(si, "Delta Time"), SUB)
ri, ro = zone(t, "Repeat")
ri.inputs["Iterations"].default_value = SUB
link(t, out(si, "Geometry"), ri.inputs["Geometry"])

def named(name, vec=False):
    return out(node(t, "Named Attribute", {"Name": name}, data_type="FLOAT_VECTOR" if vec else "FLOAT"), "Attribute")
def store(geo, name, val, vec=True):
    return out(node(t, "Store Named Attribute", {"Geometry": geo, "Name": name, "Value": val}, data_type="FLOAT_VECTOR" if vec else "FLOAT", domain="POINT"))
def length(v): return out(node(t, "Vector Math", {0: v}, operation="LENGTH"), "Value")
def flat(v):  # drop y: the slice stays 2D
    s = node(t, "Separate XYZ", {"Vector": v}); return xyz(t, out(s, "X"), 0.0, out(s, "Z"))

# 1) predict: save old position, gravity, move
a = store(out(ri, "Geometry"), "old", out(node(t, "Position")))
v = vmath(t, "ADD", named("vel", True), xyz(t, z=fmath(t, "MULTIPLY", h, -9.8)))
a = store(a, "vel", v)
a = out(node(t, "Set Position", {"Geometry": a, "Offset": vmath(t, "SCALE", v, scale=h)}))

# 2) density grid from the particles; pressure = how far a particle is over the rest density;
#    rasterize the pressure into a second grid and push particles down its gradient (high -> low)
ras = node(t, "Rasterize Points", {"Points": a, "Voxel Size": 2.0 * S})
ras.rasterize_items.new("Density")
ras.inputs["Density"].default_value = 1.0
dens = out(ras, "Density")
pos = out(node(t, "Position"))
rho = out(node(t, "Sample Grid", {"Grid": dens, "Position": pos}, data_type="FLOAT"), "Value")
RHO0 = float(os.environ.get("RHO0", "4.0")); K = float(os.environ.get("K", "0.02"))
a = store(a, "rho", rho, vec=False)
a = store(a, "p", fmath(t, "MAXIMUM", fmath(t, "SUBTRACT", named("rho"), RHO0), 0.0), vec=False)
ras2 = node(t, "Rasterize Points", {"Points": a, "Voxel Size": 2.0 * S})
ras2.rasterize_items.new("Pressure")
link(t, named("p"), ras2.inputs["Pressure"])
grad = out(node(t, "Grid Gradient", {"Grid": out(ras2, "Pressure")}), "Gradient")
gsamp = out(node(t, "Sample Grid", {"Grid": grad, "Position": pos}, data_type="VECTOR"), "Value")
dpush = vmath(t, "SCALE", flat(gsamp), scale=-K)
dl = fmath(t, "MAXIMUM", length(dpush), 0.00001)
dpush = vmath(t, "SCALE", dpush, scale=fmath(t, "MINIMUM", 1.0, fmath(t, "DIVIDE", 0.3 * S, dl)))  # cap the push per substep

# 3) keep neighbours at least 0.9 S apart (nearest neighbour only: cheap)
near = node(t, "Index of Nearest", {"Position": pos})
npos = out(node(t, "Evaluate at Index", {"Value": pos, "Index": out(near, "Index")}, data_type="FLOAT_VECTOR", domain="POINT"), "Value")
away = vmath(t, "SUBTRACT", pos, npos)
dist = fmath(t, "MAXIMUM", length(away), 0.0001)
ov = fmath(t, "MULTIPLY", fmath(t, "MAXIMUM", fmath(t, "SUBTRACT", 0.9 * S, dist), 0.0), out(near, "Has Neighbor"))
npush = vmath(t, "SCALE", flat(vmath(t, "DIVIDE", away, xyz(t, dist, dist, dist))), scale=fmath(t, "MULTIPLY", ov, 0.5))
a = out(node(t, "Set Position", {"Geometry": a, "Offset": vmath(t, "ADD", dpush, npush)}))

# 4) box walls: clamp, then velocity = (new - old) / dt
p = node(t, "Separate XYZ", {"Vector": out(node(t, "Position"))})
m = 0.08
cl = xyz(t, fmath(t, "MINIMUM", fmath(t, "MAXIMUM", out(p, "X"), -W / 2 + m), W / 2 - m), 0.0, fmath(t, "MAXIMUM", out(p, "Z"), m))
a = out(node(t, "Set Position", {"Geometry": a, "Position": cl}))
vn = vmath(t, "SCALE", vmath(t, "SUBTRACT", out(node(t, "Position")), named("old", True)), scale=fmath(t, "DIVIDE", 0.9995, h))
vl = fmath(t, "MAXIMUM", length(vn), 0.0001)
vn = vmath(t, "SCALE", vn, scale=fmath(t, "MINIMUM", 1.0, fmath(t, "DIVIDE", 7.0, vl)))  # speed cap
a = store(a, "vel", vn)
link(t, a, ro.inputs["Geometry"])
link(t, out(ro, "Geometry"), so.inputs["Geometry"])
final = out(so, "Geometry")

if DEBUG:
    finish(t, gout, out(node(t, "Points to Vertices", {"Points": final})))
    sc = bpy.context.scene
    for f in range(1, 41):
        sc.frame_set(f)
        if f in (2, 10, 40):
            e = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
            rv = [x.value for x in e.attributes["rho"].data]; zs = [v.co.z for v in e.vertices]; xs = [v.co.x for v in e.vertices]
            print("D", f, len(rv), "rho mean %.2f max %.2f" % (sum(rv) / len(rv), max(rv)), "x %.2f..%.2f z %.2f..%.2f" % (min(xs), max(xs), min(zs), max(zs)))
    sys.exit()

# water surface: particles -> SDF -> mesh (a thin slab), plus a glass box
sdf = node(t, "Points to SDF Grid", {"Points": final, "Radius": 0.2, "Voxel Size": 0.06})
water = node(t, "Grid to Mesh", {"Grid": out(sdf), "Threshold": 0.0, "Adaptivity": 0.0})
water = out(node(t, "Set Shade Smooth", {"Mesh": out(water, "Mesh")}))
wm = material("Water", C["blue"], 0.08, emission=0.25)
speed = vmath(t, "SCALE", named("vel", True), scale=1.0)
finish(t, gout, set_material(t, water, wm))

# box: back panel and thin rails
bk = mesh_object("Back", "plane", size=1, location=(0, 0.35, H / 2 - 0.1)); bk.scale = (W + 1.0, H + 1.0, 1); bk.rotation_euler = (1.5708, 0, 0)
bk.data.materials.append(material("Back", (0.06, 0.065, 0.08), 0.9))
rm = material("Rail", C["white"], 0.3, 0.6)
for loc, sc_ in (((-W/2 - 0.04, 0, H/2), (0.08, 0.5, H)), ((W/2 + 0.04, 0, H/2), (0.08, 0.5, H)), ((0, 0, -0.04), (W + 0.16, 0.5, 0.08))):
    c = mesh_object("Rail", "cube", location=loc); c.scale = sc_; c.data.materials.append(rm)

render_anim("particle-fluid")
