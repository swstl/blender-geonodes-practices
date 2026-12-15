"""Hello, modifier: one node group, three objects, different modifier settings."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

reset()
camera((0, -14, 6.5), (0, 0, 1.2), lens=42)
ground()

# One shared group: incoming mesh -> Transform Geometry, with Translation / Rotation / Scale
# exposed to the modifier panel, plus the stretch goal 'Use Sphere' (Switch).
first = mesh_object("Tall", "cube", size=1)
t, gin, gout = gn(first, "Hello Modifier")
for name, kind in [("Translation", "NodeSocketVector"), ("Rotation", "NodeSocketRotation"),
                   ("Scale", "NodeSocketVector"), ("Use Sphere", "NodeSocketBool")]:
    t.interface.new_socket(name, in_out="INPUT", socket_type=kind)
t.interface.items_tree["Scale"].default_value = (1, 1, 1)

sphere = node(t, "UV Sphere", {"Radius": 0.5, "Segments": 32, "Rings": 16})
mesh = node(t, "Switch", {"Switch": out(gin, "Use Sphere"), "False": out(gin, "Geometry"), "True": out(sphere)},
            input_type="GEOMETRY")
xf = node(t, "Transform Geometry", {"Geometry": out(mesh), "Translation": out(gin, "Translation"),
                                    "Rotation": out(gin, "Rotation"), "Scale": out(gin, "Scale")})
finish(t, gout, out(xf))


def settings(obj, translation, rotation_deg, scale, color, sphere=False):
    if obj is not first:
        obj.modifiers.new("GeometryNodes", "NODES").node_group = t
    # Blender 5.3: modifier input values live in mod.properties.inputs.<socket identifier>.value
    inputs = obj.modifiers["GeometryNodes"].properties.inputs
    ids = {i.name: i.identifier for i in t.interface.items_tree if i.in_out == "INPUT"}
    getattr(inputs, ids["Translation"]).value = translation
    getattr(inputs, ids["Rotation"]).value = [math.radians(a) for a in rotation_deg]
    getattr(inputs, ids["Scale"]).value = scale
    getattr(inputs, ids["Use Sphere"]).value = sphere
    obj.data.materials.append(material(obj.name, color, roughness=0.45))


# All three objects sit at the origin: the modifier sliders alone place, turn and size them.
settings(first, (-3.6, 0, 1.6), (0, 0, 35), (0.9, 0.9, 3.2), C["orange"])
settings(mesh_object("Flat", "cube", size=1), (0, 0.4, 0.2), (0, 0, 15), (3.0, 2.4, 0.4), C["teal"])
settings(mesh_object("Tilted", "cube", size=1), (3.4, -0.4, 0.75), (28, 22, 10), (1.1, 1.1, 1.1), C["purple"])

render_still("hello-modifier")
