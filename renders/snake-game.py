"""Snake in a Simulation Zone. The steering Empty is keyframed (it sits on the food), so the snake chases, eats and grows."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

NF, T, B = 96, 3, 6  # frames, frames per step, board half size


def food_at(k):  # k-th food cell: deterministic "random" so the Empty can be keyframed (also built in nodes below)
    return ((k * 8 + 3) % 9 - 4, (k * 6 + 4) % 7 - 3)


sg2 = lambda v: (v > 0) - (v < 0) + 1 - abs((v > 0) - (v < 0))


def mirror():
    """Same rules as the node tree: returns [(frame, food_k)] key times for the Empty."""
    body, d, k, keys = [(0, 0), (-1, 0), (-2, 0)], (1, 0), 0, [(1, 0)]
    sg = lambda v: (v > 0) - (v < 0)
    for f in range(2, NF + 1):
        if f % T:
            continue
        fx, fy = food_at(k)
        dx, dy = fx - body[0][0], fy - body[0][1]
        c = (sg(dx), 0) if abs(dx) > abs(dy) else (0, sg(dy))
        if (c[0] + d[0], c[1] + d[1]) == (0, 0):  # straight back: turn 90 degrees instead
            c = (0, sg2(dy)) if d[0] else (sg2(dx), 0)
        d = c
        h = (body[0][0] + d[0], body[0][1] + d[1])
        assert abs(h[0]) <= B and abs(h[1]) <= B and h not in body[:-1], (f, h)
        tail = body[-1]
        body = [h] + body[:-1]
        if h == (fx, fy):
            body.append(tail)
            k += 1
            keys.append((f + 1, k))
    return keys, k


keys, eaten = mirror()
print("foods eaten", eaten, keys)

reset(frames=(1, NF))
bpy.context.scene.eevee.taa_render_samples = 16
camera((0, -13, 14), (0, 1.5, 0), lens=36)
bpy.data.objects["Sun"].data.energy = 2.5

steer = empty("Steer")
steer.empty_display_type = "SPHERE"
prev_k = 0
for f, k in keys:  # hold each value until the next change (key the old value just before it jumps)
    for ff, kk in ((f - 1, prev_k), (f, k)):
        if ff >= 1:
            steer.location = (*food_at(kk), 0)
            steer.keyframe_insert("location", frame=ff)
    prev_k = k

obj = empty_mesh_object("Snake")
t, gin, gout = gn(obj)

# ---- initial state
line = node(t, "Mesh Line", {"Count": 3, "Start Location": (0, 0, 0), "Offset": (-1, 0, 0)})
snake0 = out(node(t, "Mesh to Points", {"Mesh": out(line)}))

def food_nodes(k):  # same formula as food_at, as nodes
    fx = fmath(t, "SUBTRACT", fmath(t, "FLOORED_MODULO", fmath(t, "ADD", fmath(t, "MULTIPLY", k, 8.0), 3.0), 9.0), 4.0)
    fy = fmath(t, "SUBTRACT", fmath(t, "FLOORED_MODULO", fmath(t, "ADD", fmath(t, "MULTIPLY", k, 6.0), 4.0), 7.0), 3.0)
    return xyz(t, fx, fy, 0)

si, so = zone(t, "Simulation")
so.state_items.new("VECTOR", "Food")
so.state_items.new("VECTOR", "Dir")
so.state_items.new("INT", "Score")
link(t, snake0, si.inputs["Geometry"])
link(t, food_nodes(0.0), si.inputs["Food"])
si.inputs["Dir"].default_value = (1, 0, 0)
si.inputs["Score"].default_value = 0

geo, food, d0, score = (out(si, n) for n in ("Geometry", "Food", "Dir", "Score"))
head = out(node(t, "Sample Index", {"Geometry": geo, "Value": out(node(t, "Position")), "Index": 0}, data_type="FLOAT_VECTOR", domain="POINT"), "Value")
count = out(node(t, "Domain Size", {"Geometry": geo}), "Point Count")
pos = out(node(t, "Position"))
tail = out(node(t, "Sample Index", {"Geometry": geo, "Value": pos, "Index": fmath(t, "SUBTRACT", count, 1)}, data_type="FLOAT_VECTOR", domain="POINT"), "Value")

# input: turn toward the Empty along the larger axis, never straight back
target = out(node(t, "Object Info", {"Object": steer}), "Location")
dv = vmath(t, "SUBTRACT", target, head)
sx, sy = node(t, "Separate XYZ", {"Vector": dv}), None
dx, dy = out(sx, "X"), out(sx, "Y")
use_x = out(node(t, "Compare", {"A": fmath(t, "ABSOLUTE", dx), "B": fmath(t, "ABSOLUTE", dy)}, data_type="FLOAT", operation="GREATER_THAN"))
cand = out(node(t, "Switch", {"Switch": use_x, "False": xyz(t, 0, fmath(t, "SIGN", dy), 0), "True": xyz(t, fmath(t, "SIGN", dx), 0, 0)}, input_type="VECTOR"))
back = out(node(t, "Compare", {"A": vmath(t, "LENGTH", vmath(t, "ADD", cand, d0)), "B": 0.1}, data_type="FLOAT", operation="LESS_THAN"))
sg2 = lambda v: fmath(t, "ADD", fmath(t, "SUBTRACT", fmath(t, "SIGN", v), fmath(t, "ABSOLUTE", fmath(t, "SIGN", v))), 1.0) if False else fmath(t, "SUBTRACT", fmath(t, "ADD", fmath(t, "SIGN", v), 1.0), fmath(t, "ABSOLUTE", fmath(t, "SIGN", v)))
horiz = out(node(t, "Compare", {"A": fmath(t, "ABSOLUTE", out(node(t, "Separate XYZ", {"Vector": d0}), "X")), "B": 0.5}, data_type="FLOAT", operation="GREATER_THAN"))
turn = out(node(t, "Switch", {"Switch": horiz, "False": xyz(t, sg2(dx), 0, 0), "True": xyz(t, 0, sg2(dy), 0)}, input_type="VECTOR"))
newdir = out(node(t, "Switch", {"Switch": back, "False": cand, "True": turn}, input_type="VECTOR"))
newhead = vmath(t, "ADD", head, newdir)

# move: segment i takes the place of segment i-1, head steps forward
idx = out(node(t, "Index"))
prev = out(node(t, "Evaluate at Index", {"Value": pos, "Index": fmath(t, "SUBTRACT", idx, 1)}, data_type="FLOAT_VECTOR", domain="POINT"), "Value")
is_head = out(node(t, "Compare", {"A": idx, "B": 0}, data_type="INT", operation="EQUAL"))
newpos = out(node(t, "Switch", {"Switch": is_head, "False": prev, "True": newhead}, input_type="VECTOR"))
moved = out(node(t, "Set Position", {"Geometry": geo, "Position": newpos}))
# eat: head on the food -> keep the old tail as a new last segment, score + 1, food jumps on
eat = out(node(t, "Compare", {"A": vmath(t, "DISTANCE", newhead, food), "B": 0.1}, data_type="FLOAT", operation="LESS_THAN"))
newpt = out(node(t, "Points", {"Count": 1, "Position": tail}))
grown = out(node(t, "Switch", {"Switch": eat, "False": moved}, input_type="GEOMETRY"))
j = node(t, "Join Geometry")
link(t, newpt, j.inputs[0]); link(t, moved, j.inputs[0])  # multi-input joins in reverse link order: moved first
link(t, out(j), node_in := grown.node.inputs["True"])
new_score = fmath(t, "ADD", score, out(node(t, "Switch", {"Switch": eat, "False": 0, "True": 1}, input_type="INT")))
new_food = out(node(t, "Switch", {"Switch": eat, "False": food, "True": food_nodes(new_score)}, input_type="VECTOR"))

frame = out(node(t, "Scene Time"), "Frame")
tick = out(node(t, "Compare", {"A": fmath(t, "FLOORED_MODULO", frame, float(T)), "B": 0.5}, data_type="FLOAT", operation="LESS_THAN"))
def gate(new, old, kind):
    return out(node(t, "Switch", {"Switch": tick, "False": old, "True": new}, input_type=kind))
link(t, gate(grown, geo, "GEOMETRY"), so.inputs["Geometry"])
link(t, gate(new_food, food, "VECTOR"), so.inputs["Food"])
link(t, gate(newdir, d0, "VECTOR"), so.inputs["Dir"])
link(t, gate(new_score, score, "INT"), so.inputs["Score"])

# ---- drawing
sg, sf, ss = (out(so, n) for n in ("Geometry", "Food", "Score"))
def cube(size, z):
    c = node(t, "Cube", {"Size": size})
    return out(node(t, "Transform Geometry", {"Geometry": out(c, "Mesh"), "Translation": (0, 0, z)}))
idx2 = out(node(t, "Index"))
isH = out(node(t, "Compare", {"A": idx2, "B": 0}, data_type="INT", operation="EQUAL"))
isB = out(node(t, "Boolean Math", {0: isH}, operation="NOT"))
head_m = material("Head", C["yellow"], roughness=0.3)
body_m = material("Body", C["teal"], roughness=0.4)
hi = set_material(t, out(node(t, "Instance on Points", {"Points": sg, "Selection": isH, "Instance": cube((0.9, 0.9, 0.9), 0.45)})), head_m)
bi = set_material(t, out(node(t, "Instance on Points", {"Points": sg, "Selection": isB, "Instance": cube((0.8, 0.8, 0.7), 0.35)})), body_m)
fp = node(t, "Points", {"Count": 1, "Position": sf})
sph = node(t, "UV Sphere", {"Radius": 0.4})
sph = node(t, "Transform Geometry", {"Geometry": out(sph, "Mesh"), "Translation": (0, 0, 0.4)})
fi = set_material(t, out(node(t, "Instance on Points", {"Points": out(fp), "Instance": out(sph)})), material("Food", C["red"], roughness=0.25, emission=0.4))

# checker board
n = 2 * B + 1
bg = node(t, "Grid", {"Size X": 2.0 * B, "Size Y": 2.0 * B, "Vertices X": n, "Vertices Y": n})
bp = node(t, "Mesh to Points", {"Mesh": out(bg, "Mesh")})
p = out(node(t, "Position"))
sp = node(t, "Separate XYZ", {"Vector": p})
chk = fmath(t, "FLOORED_MODULO", fmath(t, "ADD", out(sp, "X"), out(sp, "Y")), 2.0)
bi_ = node(t, "Instance on Points", {"Points": out(bp), "Instance": cube((0.98, 0.98, 0.2), -0.1)})
bst = node(t, "Store Named Attribute", {"Geometry": out(bi_), "Name": "c", "Value": chk}, data_type="FLOAT", domain="INSTANCE")
board = set_material(t, out(bst), attr_material("Board", "c", [(0.0, (0.07, 0.08, 0.10)), (1.0, (0.11, 0.12, 0.15))], roughness=0.9, attr_type="INSTANCER"))

# score above the board
txt = node(t, "String to Curves", {"String": out(node(t, "Value to String", {"Value": ss, "Decimals": 0})), "Size": 1.8, "Align X": "Center"})
fill = node(t, "Fill Curve", {"Curve": out(txt, "Curve Instances")})
rt = node(t, "Transform Geometry", {"Geometry": out(fill), "Translation": (0, B + 0.6, 1.0), "Rotation": (1.5708, 0, 0)})
sc = set_material(t, out(rt), material("Score", C["orange"], roughness=0.4, emission=0.8))

fin = node(t, "Join Geometry")
for g in (hi, bi, fi, board, sc):
    link(t, g, fin.inputs[0])
finish(t, gout, out(fin))

render_anim("snake-game")
