"""Orbiting blobs merged into one smooth surface with SDF volume grids."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

N = 72
reset(frames=(1, N))
camera((4.6, -6.6, 3.2), (0, 0, 1.3), lens=45)
ground(z=-0.2)
obj = empty_mesh_object("Blobs")
t, gin, gout = gn(obj)

fr = out(node(t, "Scene Time"), "Frame")
T = fmath(t, "MULTIPLY", fmath(t, "SUBTRACT", fr, 1), 2 * math.pi / N)   # one full turn over N frames
i = fmath(t, "MULTIPLY", out(node(t, "Index")), 1.0)
def wave(freq, ph, k, f=fmath):  # sin(freq*T + ph*i)
    return fmath(t, "SINE", fmath(t, "ADD", fmath(t, "MULTIPLY", T, freq), fmath(t, "MULTIPLY", i, ph)))
x = fmath(t, "MULTIPLY", wave(1, 1.7, 0), 0.95)
y = fmath(t, "MULTIPLY", wave(2, 2.3, 0), 0.7)
z = fmath(t, "ADD", fmath(t, "MULTIPLY", wave(1, 1.1, 0), 0.7), 1.3)
radius = fmath(t, "ADD", fmath(t, "MULTIPLY", fmath(t, "SINE", fmath(t, "MULTIPLY", i, 2.1)), 0.1), 0.72)
pts = node(t, "Points", {"Count": 6, "Position": xyz(t, x, y, z), "Radius": radius})
sdf = node(t, "Points to SDF Grid", {"Points": out(pts), "Radius": radius, "Voxel Size": 0.07})
fil = node(t, "SDF Grid Fillet", {"Grid": out(sdf), "Iterations": 20})
mesh = node(t, "Grid to Mesh", {"Grid": out(fil)})
smooth = node(t, "Set Shade Smooth", {"Mesh": out(mesh)})
mat = material("Wax", C["orange"], roughness=0.25, emission=0.15)
finish(t, gout, set_material(t, out(smooth), mat))
render_anim("sdf-blobs")
