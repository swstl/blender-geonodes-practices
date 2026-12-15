"""Rock scatter: Poisson-disk points, random rock from a collection, random rotation and scale."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

reset()
camera((0, -19, 12.5), (0, 0, 0), lens=45)
ground(z=-0.02, color=(0.10, 0.11, 0.09))

# three rock shapes in a hidden collection: displaced ico spheres
col = bpy.data.collections.new("Rocks")
bpy.context.scene.collection.children.link(col)
rock_mat = material("Rock", C["grey"], roughness=0.85)
rock_mat2 = material("Rock2", (0.34, 0.27, 0.20), roughness=0.85)
import random
for k, (sub, sq) in enumerate([(2, (1, 0.8, 0.7)), (2, (1.2, 0.9, 0.6)), (1, (0.9, 1.0, 1.1))]):
    o = mesh_object(f"Rock{k}", "ico_sphere", subdivisions=sub, radius=0.5)
    bpy.context.scene.collection.objects.unlink(o)
    col.objects.link(o)
    random.seed(k + 3)
    for v in o.data.vertices:
        f = 1 + random.uniform(-0.18, 0.18)
        v.co.x *= f * sq[0]; v.co.y *= f * sq[1]; v.co.z *= f * sq[2]
    o.data.materials.append(rock_mat if k != 1 else rock_mat2)
    for p in o.data.polygons: p.use_smooth = False
    o.hide_render = True  # collection info still instances it

obj = empty_mesh_object("Scatter")
t, gin, gout = gn(obj)
t.interface.new_socket("Seed", in_out="INPUT", socket_type="NodeSocketInt")
gp = node(t, "Grid", {"Size X": 16, "Size Y": 10, "Vertices X": 2, "Vertices Y": 2})
dist = node(t, "Distribute Points on Faces", {"Mesh": out(gp), "Distance Min": 1.5, "Density Max": 3.0, "Seed": out(gin, "Seed")},
            distribute_method="POISSON")
ci = node(t, "Collection Info", {"Separate Children": True, "Reset Children": True}, transform_space="RELATIVE")
ci.inputs["Collection"].default_value = col
rot = node(t, "Random Value", {"Min": (0, 0, 0), "Max": (0, 0, 6.28), "Seed": 1}, data_type="FLOAT_VECTOR")
scl = node(t, "Random Value", {"Min": 0.9, "Max": 2.0, "Seed": 2}, data_type="FLOAT")
inst = node(t, "Instance on Points", {"Points": out(dist, "Points"), "Instance": out(ci, "Instances"), "Pick Instance": True,
            "Rotation": out(rot, "Value"), "Scale": vmath(t, "SCALE", (1, 1, 1), scale=out(scl, "Value"))})
finish(t, gout, out(node(t, "Realize Instances", {"Geometry": out(inst)})))
render_still("rock-scatter")
