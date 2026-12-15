"""One Scatter group, three rotation closures: random tilt, look at a target, follow the normal."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

reset()
camera((0, -14, 4.6), (0, 0, 0.5), lens=42)
ground(z=-1.3)
empty_light = bpy.data.lights.new("Key", "AREA"); empty_light.energy = 600; empty_light.size = 6
lo = bpy.data.objects.new("Key", empty_light); lo.location = (0, -6, 8); bpy.context.scene.collection.objects.link(lo); look_at(lo, (0, 0, 0))

# ---- the reusable Scatter group: Mesh + Rotation closure -> geometry
sg = bpy.data.node_groups.new("Scatter", "GeometryNodeTree")
sg.interface.new_socket("Mesh", in_out="INPUT", socket_type="NodeSocketGeometry")
sg.interface.new_socket("Rotation Closure", in_out="INPUT", socket_type="NodeSocketClosure")
sg.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
gi = sg.nodes.new("NodeGroupInput"); go = sg.nodes.new("NodeGroupOutput")
dist = node(sg, "Distribute Points on Faces", {"Mesh": gi.outputs["Mesh"], "Density": 22, "Seed": 3}, distribute_method="RANDOM")
ev = node(sg, "Evaluate Closure")
ev.input_items.new("VECTOR", "Position"); ev.input_items.new("VECTOR", "Normal"); ev.output_items.new("ROTATION", "Rotation")
sg.links.new(gi.outputs["Rotation Closure"], ev.inputs["Closure"])
sg.links.new(node(sg, "Position").outputs[0], ev.inputs["Position"])
sg.links.new(dist.outputs["Normal"], ev.inputs["Normal"])
cone = node(sg, "Cone", {"Radius Bottom": 0.07, "Depth": 0.5, "Vertices": 12})
shift = node(sg, "Transform Geometry", {"Geometry": out(cone), "Translation": (0, 0, 0.25)})  # base sits on the surface
inst = node(sg, "Instance on Points", {"Points": dist.outputs["Points"], "Instance": out(shift), "Rotation": ev.outputs["Rotation"]})
sg.links.new(inst.outputs[0], go.inputs[0])

# ---- main tree: three spheres, three closures
obj = empty_mesh_object("Closures")
t, gin, gout = gn(obj)
cols = [C["orange"], C["teal"], C["yellow"]]
parts = []
for k in range(3):
    x = (k - 1) * 3.6
    sph = node(t, "UV Sphere", {"Radius": 1.3, "Segments": 32, "Rings": 16})
    i, o = zone(t, "Closure")
    o.input_items.new("VECTOR", "Position"); o.input_items.new("VECTOR", "Normal"); o.output_items.new("ROTATION", "Rotation")
    if k == 0:    # random tilt
        rv = node(t, "Random Value", {"Min": (-1.0, -1.0, 0.0), "Max": (1.0, 1.0, 6.28), "Seed": 5}, data_type="FLOAT_VECTOR")
        rot = node(t, "Euler to Rotation", {"Euler": rv.outputs[0]}).outputs[0]
    elif k == 1:  # look at a point above the sphere
        d = vmath(t, "SUBTRACT", (0.0, 0.0, 2.0), i.outputs["Position"])
        rot = node(t, "Align Rotation to Vector", {"Vector": d}, axis="Z").outputs[0]
    else:         # follow the normal
        rot = node(t, "Align Rotation to Vector", {"Vector": i.outputs["Normal"]}, axis="Z").outputs[0]
    t.links.new(rot, o.inputs["Rotation"])
    g = t.nodes.new("GeometryNodeGroup"); g.node_tree = sg
    t.links.new(out(sph), g.inputs["Mesh"]); t.links.new(o.outputs["Closure"], g.inputs["Rotation Closure"])
    arrows = set_material(t, g.outputs[0], material(f"Arrow{k}", cols[k], 0.4))
    base = set_material(t, out(sph), material(f"Ball{k}", C["grey"], 0.6))
    j = node(t, "Join Geometry"); t.links.new(base, j.inputs[0]); t.links.new(arrows, j.inputs[0])
    parts.append(node(t, "Transform Geometry", {"Geometry": out(j), "Translation": (x, 0, 0)}).outputs[0])
allj = node(t, "Join Geometry")
for p in parts: t.links.new(p, allj.inputs[0])
finish(t, gout, out(allj))
render_still("closures")
