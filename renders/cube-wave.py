"""Cube grid wave: ripples of cubes rolling out from the center."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

reset(frames=(1, 48))
camera((13, -13, 11), (0, 0, -0.5), lens=45)

obj = empty_mesh_object("Wave")
t, gin, gout = gn(obj)

grid = node(t, "Grid", {"Size X": 10, "Size Y": 10, "Vertices X": 20, "Vertices Y": 20})
pos = node(t, "Position")
dist = vmath(t, "LENGTH", out(pos))
time = node(t, "Scene Time")
# phase = distance * 1.6 - frame * (2pi / 48): one full ripple cycle per loop
phase = fmath(t, "SUBTRACT", fmath(t, "MULTIPLY", dist, 1.6), fmath(t, "MULTIPLY", out(time, "Frame"), 2 * 3.14159265 / 48))
height = fmath(t, "MULTIPLY", fmath(t, "SINE", phase), 0.6)
moved = node(t, "Set Position", {"Geometry": out(grid), "Offset": xyz(t, z=height)})

cube = node(t, "Cube", {"Size": (0.4, 0.4, 0.4)})
inst = node(t, "Instance on Points", {"Points": out(moved), "Instance": out(cube)})
# color: store the wave height per instance, read it in the material
store = node(t, "Store Named Attribute", {"Geometry": out(inst), "Name": "h", "Value": fmath(t, "MULTIPLY_ADD", height, 0.8, 0.5)},
             data_type="FLOAT", domain="INSTANCE")
mat = attr_material("Wave", "h", [(0.0, C["teal"]), (1.0, C["orange"])], roughness=0.4, attr_type="INSTANCER")
finish(t, gout, set_material(t, out(store), mat))

render_anim("cube-wave")
