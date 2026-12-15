"""Noise terrain: a grid displaced by noise, colored by height and slope."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

reset()
camera((9.5, -9.5, 7.5), (0, 0, -0.4), lens=40)

obj = empty_mesh_object("Terrain")
t, gin, gout = gn(obj)

HEIGHT = 6.0
grid = node(t, "Grid", {"Size X": 10, "Size Y": 10, "Vertices X": 200, "Vertices Y": 200})
pos = out(node(t, "Position"))
noise = node(t, "Noise Texture", {"Vector": vmath(t, "SCALE", pos, scale=0.18), "Scale": 1.0,
                                  "Detail": 3.0, "Roughness": 0.5})
z = fmath(t, "MULTIPLY", fmath(t, "SUBTRACT", out(noise, "Factor"), 0.5), HEIGHT)
moved = node(t, "Set Position", {"Geometry": out(grid), "Offset": xyz(t, z=z)})

# after displacing: height = Position Z, slope = Normal Z (1 = flat, 0 = vertical)
pz = out(node(t, "Separate XYZ", {"Vector": out(node(t, "Position"))}), "Z")
nz = out(node(t, "Separate XYZ", {"Vector": out(node(t, "Normal"))}), "Z")
s1 = node(t, "Store Named Attribute", {"Geometry": out(moved), "Name": "height", "Value": pz}, data_type="FLOAT", domain="POINT")
s2 = node(t, "Store Named Attribute", {"Geometry": out(s1), "Name": "slope", "Value": nz}, data_type="FLOAT", domain="POINT")
smooth = node(t, "Set Shade Smooth", {"Mesh": out(s2)})


def terrain_material():
    """height -> green..snow ramp, slope -> rock mix."""
    m = bpy.data.materials.new("Terrain")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.85

    def ramp(attr, stops):
        a = nt.nodes.new("ShaderNodeAttribute")
        a.attribute_name = attr
        r = nt.nodes.new("ShaderNodeValToRGB")
        els = r.color_ramp.elements
        els[0].position, els[0].color = stops[0][0], (*stops[0][1], 1)
        els[1].position, els[1].color = stops[-1][0], (*stops[-1][1], 1)
        for p, c in stops[1:-1]:
            els.new(p).color = (*c, 1)
        nt.links.new(a.outputs["Fac"], r.inputs["Fac"])
        return r.outputs["Color"]

    # heights run from about -HEIGHT/3 to +HEIGHT/3
    by_height = ramp("height", [(-0.4, C["green"]), (0.5, (0.26, 0.42, 0.12)), (1.0, C["white"]), (2.0, (0.95, 0.95, 0.95))])
    rocky = ramp("slope", [(0.72, (1, 1, 1)), (0.9, (0, 0, 0))])  # steep -> 1
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(rocky, mix.inputs["Factor"])
    nt.links.new(by_height, mix.inputs[6])  # A (color)
    mix.inputs[7].default_value = (*C["brown"], 1)  # B (color)
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    return m


finish(t, gout, set_material(t, out(smooth), terrain_material()))

render_still("noise-terrain")
