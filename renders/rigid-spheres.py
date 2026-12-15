"""Ball pit: ~300 spheres pour into a bowl. PBD substeps in a Repeat Zone inside a Simulation Zone."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

N, COUNT, SUB, R = 96, 300, 6, 4.0
reset(frames=(1, N))
bpy.context.scene.eevee.taa_render_samples = 24
camera((11, -12, 7), (0, 0, -1.4), lens=38)
ground(size=80, z=-R - 0.05, color=(0.04, 0.045, 0.055))

obj = empty_mesh_object("BallPit")
t, gin, gout = gn(obj)

# bowl: lower half of a sphere (also the collider)
sph = node(t, "UV Sphere", {"Radius": R, "Segments": 48, "Rings": 24})
bowl = node(t, "Delete Geometry", {"Geometry": out(sph, "Mesh"),
        "Selection": out(node(t, "Compare", {"A": out(node(t, "Separate XYZ", {"Vector": out(node(t, "Position"))}), "Z"), "B": 0.01}, data_type="FLOAT", operation="GREATER_THAN"))})
bowl = out(node(t, "Set Shade Smooth", {"Mesh": out(bowl)}))

# start: a tall stream of spheres above the bowl
pts = node(t, "Points", {"Count": COUNT})
i0 = out(node(t, "Index"))
ang = fmath(t, "MULTIPLY", i0, 2.39996)  # golden angle
rad = fmath(t, "MULTIPLY", fmath(t, "SQRT", fmath(t, "DIVIDE", fmath(t, "ADD", i0, 0.5), COUNT)), 1.9)
rj = out(node(t, "Random Value", {"Min": (-0.15,-0.15,-0.15), "Max": (0.15,0.15,0.15), "Seed": 3}, data_type="FLOAT_VECTOR"), "Value")
p0 = vmath(t, "ADD", xyz(t, fmath(t, "MULTIPLY", fmath(t, "COSINE", ang), rad), fmath(t, "MULTIPLY", fmath(t, "SINE", ang), rad),
                         fmath(t, "ADD", 0.5, fmath(t, "MULTIPLY", i0, 0.03))), rj)
g = node(t, "Set Position", {"Geometry": out(pts), "Position": p0})
rr = out(node(t, "Random Value", {"Min": 0.22, "Max": 0.42, "Seed": 5}, data_type="FLOAT"), "Value")
cc = out(node(t, "Random Value", {"Min": 0.0, "Max": 1.0, "Seed": 8}, data_type="FLOAT"), "Value")
for name, val, dt_ in (("r", rr, "FLOAT"), ("c", cc, "FLOAT"), ("vel", (0.0, 0.0, 0.0), "FLOAT_VECTOR"), ("old", (0.0, 0.0, 0.0), "FLOAT_VECTOR"), ("corr", (0.0, 0.0, 0.0), "FLOAT_VECTOR")):
    g = node(t, "Store Named Attribute", {"Geometry": out(g), "Name": name, "Value": val}, data_type=dt_, domain="POINT")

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

pos = out(node(t, "Position"))
a = store(out(ri, "Geometry"), "old", pos)
v = vmath(t, "ADD", named("vel", True), xyz(t, z=fmath(t, "MULTIPLY", h, -9.8)))
a = store(a, "vel", v)
a = out(node(t, "Set Position", {"Geometry": a, "Offset": vmath(t, "SCALE", v, scale=h)}))

# sphere vs sphere: push apart by half the overlap
pos = out(node(t, "Position")); r = named("r")
near = node(t, "Index of Nearest", {"Position": pos})
ev = lambda val, vec: out(node(t, "Evaluate at Index", {"Value": val, "Index": out(near, "Index")}, data_type="FLOAT_VECTOR" if vec else "FLOAT", domain="POINT"), "Value")
away = vmath(t, "SUBTRACT", pos, ev(pos, True))
dist = fmath(t, "MAXIMUM", length(away), 0.0001)
over = fmath(t, "MULTIPLY", fmath(t, "MAXIMUM", fmath(t, "SUBTRACT", fmath(t, "ADD", r, ev(r, False)), dist), 0.0), out(near, "Has Neighbor"))
c1 = vmath(t, "SCALE", vmath(t, "DIVIDE", away, xyz(t, dist, dist, dist)), scale=fmath(t, "MULTIPLY", over, 0.5))
# sphere vs bowl: Geometry Proximity to the bowl mesh
gp = node(t, "Geometry Proximity", {"Geometry": bowl}, target_element="FACES")
cp = out(gp, "Position")
d2 = vmath(t, "SUBTRACT", pos, cp)
dl = fmath(t, "MAXIMUM", length(d2), 0.0001)
pen = fmath(t, "MAXIMUM", fmath(t, "SUBTRACT", r, dl), 0.0)
c2 = vmath(t, "SCALE", vmath(t, "DIVIDE", d2, xyz(t, dl, dl, dl)), scale=pen)
a = store(a, "corr", vmath(t, "ADD", c1, c2))
a = out(node(t, "Set Position", {"Geometry": a, "Offset": named("corr", True)}))

# velocity from the move; damp it where something was touched (friction)
cl = length(named("corr", True))
touch = out(node(t, "Compare", {"A": cl, "B": 0.0005}, data_type="FLOAT", operation="GREATER_THAN"))
damp = fmath(t, "SUBTRACT", 0.9995, fmath(t, "MULTIPLY", touch, 0.08))
vnew = vmath(t, "SCALE", vmath(t, "DIVIDE", vmath(t, "SUBTRACT", out(node(t, "Position")), named("old", True)), xyz(t, h, h, h)), scale=damp)
a = store(a, "vel", vnew)
link(t, a, ro.inputs["Geometry"])
link(t, out(ro, "Geometry"), so.inputs["Geometry"])

# render: sphere instances sized by r, colored per instance
ball = node(t, "Set Shade Smooth", {"Mesh": out(node(t, "UV Sphere", {"Radius": 1.0, "Segments": 20, "Rings": 12}), "Mesh")})
inst = node(t, "Instance on Points", {"Points": out(so, "Geometry"), "Instance": out(ball), "Scale": out(node(t, "Combine XYZ", {"X": named("r"), "Y": named("r"), "Z": named("r")}))})
inst = node(t, "Store Named Attribute", {"Geometry": out(inst), "Name": "c", "Value": named("c")}, data_type="FLOAT", domain="INSTANCE")
balls = set_material(t, out(inst), attr_material("Balls", "c", [(0, C["orange"]), (0.33, C["yellow"]), (0.66, C["teal"]), (1, C["blue"])], roughness=0.3, attr_type="INSTANCER"))
bm = material("Bowl", C["grey"], 0.5); bm.use_backface_culling = False
bowlm = set_material(t, bowl, bm)
j = node(t, "Join Geometry"); link(t, balls, j.inputs[0]); link(t, bowlm, j.inputs[0])
finish(t, gout, out(j))

render_anim("rigid-spheres")
