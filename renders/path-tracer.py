"""Ray tracer in Geometry Nodes: a pixel grid shoots Raycast rays, the grid IS the picture."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

W, H, PS = 120, 75, 0.05
BOUNCES = 3
reset()
camera((1.2, -13, 1.8), (1.2, 0, 1.0), lens=42)

obj = empty_mesh_object("RayTracer")
t, gin, gout = gn(obj)

def store(geo, name, val, dtype, domain="POINT"):
    return out(node(t, "Store Named Attribute", {"Geometry": geo, "Name": name, "Value": val}, data_type=dtype, domain=domain))
def named(name, dtype):
    return out(node(t, "Named Attribute", {"Name": name}, data_type=dtype), "Attribute")
def vec(x, y, z): return (x, y, z)
V = lambda op, a, b=None, **k: vmath(t, op, a, b, **k)
def sel(c, f, tr, typ="VECTOR"):
    return out(node(t, "Switch", {"Switch": c, "False": f, "True": tr}, input_type=typ))

# ---- scene (tracer space): ground, red, mirror, yellow spheres. attrs: col (vector), m (0 diffuse, 1 mirror, 2 checker ground)
def body(geo, col, m):
    return store(store(geo, "col", col, "FLOAT_VECTOR"), "m", m, "FLOAT")
def sphere(r, loc, col, m):
    s = node(t, "UV Sphere", {"Radius": r, "Segments": 48, "Rings": 24})
    return body(out(node(t, "Transform Geometry", {"Geometry": out(s), "Translation": loc})), col, m)
gnd = body(out(node(t, "Grid", {"Size X": 30, "Size Y": 30, "Vertices X": 2, "Vertices Y": 2})), vec(0.8, 0.8, 0.8), 2.0)
scene = node(t, "Join Geometry")
for g in (gnd,
          sphere(1.0, (-1.5, 1.2, 1.0), vec(0.8, 0.1, 0.06), 0.0),
          sphere(1.3, (1.2, 0.3, 1.3), vec(0.9, 0.9, 0.95), 1.0),
          sphere(0.55, (-0.3, -1.6, 0.55), vec(0.95, 0.65, 0.08), 0.0)):
    link(t, g, scene.inputs[0])
scene = out(scene)

# ---- pixels
grid = node(t, "Grid", {"Size X": W * PS, "Size Y": H * PS, "Vertices X": W, "Vertices Y": H})
px = out(node(t, "Mesh to Points", {"Mesh": out(grid)}))
cam = (0.0, -7.0, 2.5)
f = (0.0, 7.0, -1.5); fl = (49 + 2.25) ** 0.5; f = tuple(c / fl for c in f)
right = (1.0, 0.0, 0.0)
up = (0.0, -f[2], f[1])
pos = out(node(t, "Position"))
k = 0.466 / (W * PS / 2)
d0 = V("NORMALIZE", V("ADD", V("ADD", f, V("SCALE", right, scale=fmath(t, "MULTIPLY", out(node(t, "Separate XYZ", {"Vector": pos}), "X"), k))),
                      V("SCALE", up, scale=fmath(t, "MULTIPLY", out(node(t, "Separate XYZ", {"Vector": pos}), "Y"), k))))
px = store(px, "P", cam, "FLOAT_VECTOR")
px = store(px, "D", d0, "FLOAT_VECTOR")
px = store(px, "T", (1, 1, 1), "FLOAT_VECTOR")
px = store(px, "A", (0, 0, 0), "FLOAT_VECTOR")
px = store(px, "live", 1.0, "FLOAT")

ri, ro = zone(t, "Repeat")
ri.inputs["Iterations"].default_value = BOUNCES
ro.repeat_items.clear(); ro.repeat_items.new("GEOMETRY", "Px")
link(t, px, ri.inputs[1])
g = ri.outputs[1]
P, D, T, A, live = (named(n, d) for n, d in (("P", "FLOAT_VECTOR"), ("D", "FLOAT_VECTOR"), ("T", "FLOAT_VECTOR"), ("A", "FLOAT_VECTOR"), ("live", "FLOAT")))
def cast(attr, typ, p, d):
    return node(t, "Raycast", {"Target Geometry": scene, "Attribute": attr, "Source Position": p, "Ray Direction": d, "Ray Length": 200.0}, data_type=typ)
rc = cast(named("col", "FLOAT_VECTOR") if False else (0, 0, 0), "FLOAT_VECTOR", P, D)
rm = cast(0.0, "FLOAT", P, D)
# attribute inputs need the scene attribute *names* resolved on the target: use Named Attribute fields
t.links.new(named("col", "FLOAT_VECTOR"), rc.inputs["Attribute"])
t.links.new(named("m", "FLOAT"), rm.inputs["Attribute"])
hit = out(rc, "Is Hit"); hp = out(rc, "Hit Position"); hn = out(rc, "Hit Normal")
col = out(rc, "Attribute"); m = out(rm, "Attribute")
isg = out(node(t, "Compare", {"A": m, "B": 1.5}, operation="GREATER_THAN"))
isg_f = fmath(t, "GREATER_THAN", m, 1.5)
hx = out(node(t, "Separate XYZ", {"Vector": hp}))
hy = out(node(t, "Separate XYZ", {"Vector": hp}), "Y")
chk = fmath(t, "MODULO", fmath(t, "ADD", fmath(t, "FLOOR", hx), fmath(t, "FLOOR", hy)), 2.0)
gcol = V("ADD", V("SCALE", vec(0.55, 0.57, 0.6), scale=chk), V("SCALE", vec(0.08, 0.1, 0.16), scale=fmath(t, "SUBTRACT", 1.0, chk)))
col = sel(isg, col, gcol)
Lraw = (-0.5, -0.6, 0.7); ll = sum(c * c for c in Lraw) ** 0.5; L = tuple(c / ll for c in Lraw)
org = V("ADD", hp, V("SCALE", hn, scale=0.01))
sh = out(cast(0.0, "FLOAT", org, L), "Is Hit")
lam = fmath(t, "MAXIMUM", out(node(t, "Vector Math", {0: hn, 1: L}, operation="DOT_PRODUCT"), "Value"), 0.0)
lit = fmath(t, "MULTIPLY", lam, fmath(t, "SUBTRACT", 1.0, sh))
light = fmath(t, "ADD", 0.18, fmath(t, "MULTIPLY", lit, 0.95))
isr = fmath(t, "GREATER_THAN", m, 0.5); isr = fmath(t, "SUBTRACT", isr, isg_f)  # mirror only
local = V("SCALE", col, scale=light)
dz = out(node(t, "Separate XYZ", {"Vector": D}), "Z")
sky = V("ADD", vec(0.55, 0.62, 0.78), V("SCALE", vec(-0.35, -0.3, -0.1), scale=fmath(t, "MINIMUM", fmath(t, "MAXIMUM", fmath(t, "MULTIPLY", dz, 2.5), 0.0), 1.0)))
hitf = fmath(t, "ADD", 0.0, 0.0)
hit_f = out(node(t, "Math", {0: 0.0}, operation="ADD"))
# accumulate: hit -> T * local * (1-mirror); miss -> T * sky
hitm = sel(hit, vec(0, 0, 0), vec(1, 1, 1))  # 1 where hit
contrib_hit = V("MULTIPLY", T, V("SCALE", local, scale=fmath(t, "SUBTRACT", 1.0, isr)))
contrib = sel(hit, V("MULTIPLY", T, sky), contrib_hit)
A2 = V("ADD", A, V("SCALE", contrib, scale=live))
mirr_t = V("SCALE", vec(0.9, 0.9, 0.95), scale=isr)  # throughput factor if mirror
Tn = V("MULTIPLY", T, mirr_t)
alive_n = fmath(t, "MULTIPLY", fmath(t, "MULTIPLY", live, fmath(t, "GREATER_THAN", hit_f, 0.0) if False else sel(hit, 0.0, 1.0, "FLOAT")), isr)
refl = V("REFLECT", D, hn)
g2 = store(g, "A", A2, "FLOAT_VECTOR")
g2 = store(g2, "T", Tn, "FLOAT_VECTOR")
g2 = store(g2, "live", alive_n, "FLOAT")
g2 = store(g2, "P", org, "FLOAT_VECTOR")
g2 = store(g2, "D", refl, "FLOAT_VECTOR")
link(t, g2, ro.inputs[0])
traced = ro.outputs[0]

# ---- show the pixels as emissive quads in the XZ plane, plus a small copy of the 3D scene
quad = node(t, "Grid", {"Size X": PS, "Size Y": PS, "Vertices X": 2, "Vertices Y": 2})
inst = out(node(t, "Instance on Points", {"Points": traced, "Instance": out(quad)}))
inst = store(inst, "pc", named("A", "FLOAT_VECTOR"), "FLOAT_VECTOR", "INSTANCE")
inst = out(node(t, "Transform Geometry", {"Geometry": inst, "Rotation": (1.5708, 0, 0), "Translation": (-0.8, 0, 1.4)}))
em = bpy.data.materials.new("Pixel"); em.use_nodes = True
nt = em.node_tree; nt.nodes.clear()
at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "pc"; at.attribute_type = "INSTANCER"
e = nt.nodes.new("ShaderNodeEmission"); o = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(at.outputs["Color"], e.inputs["Color"]); nt.links.new(e.outputs[0], o.inputs[0])
inst = set_material(t, inst, em)

mini = out(node(t, "Transform Geometry", {"Geometry": scene, "Translation": (0, 0, 0), "Scale": (0.4, 0.4, 0.4)}))
mini = out(node(t, "Transform Geometry", {"Geometry": mini, "Rotation": (0, 0, 0.5), "Translation": (5.6, 0, -1.2)}))
mini = out(node(t, "Delete Geometry", {"Geometry": mini, "Selection": out(node(t, "Compare", {"A": named("m", "FLOAT"), "B": 1.5}, operation="GREATER_THAN"))}))
gnd2 = body(out(node(t, "Grid", {"Size X": 3.4, "Size Y": 3.4, "Vertices X": 2, "Vertices Y": 2})), vec(.3, .3, .3), 2.0)
gnd2 = out(node(t, "Transform Geometry", {"Geometry": gnd2, "Translation": (5.6, 0, -1.2)}))
mini = set_material(t, mini, color_attr_material("MiniCol", "col", roughness=0.4))
gnd2 = set_material(t, gnd2, material("MiniGnd", (0.12, 0.13, 0.16), roughness=0.9))
final = node(t, "Join Geometry")
for x in (inst, mini, gnd2): link(t, x, final.inputs[0])
finish(t, gout, out(final))
render_still("path-tracer")
