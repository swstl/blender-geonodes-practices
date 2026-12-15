"""Cloth flag pinned on one edge, simulated with the bundled XPBD cloth assets."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

N = 72
reset(frames=(1, N))
camera((6.5, -7.5, 1.2), (0.4, 0, -1.3), lens=40)
ground(z=-3.3)

ASSET = "/home/swstl/.local/share/Steam/steamapps/common/Blender/5.3/datafiles/assets/nodes/geometry_nodes_dynamics_assets.blend"
with bpy.data.libraries.load(ASSET) as (a, b):
    b.node_groups = ["Cloth Dynamics (Experimental)", "Custom Force"]
cloth_g, force_g = b.node_groups

def group(t, g, inputs=None):
    n = t.nodes.new("GeometryNodeGroup"); n.node_tree = g
    for k, v in (inputs or {}).items(): set_input(t, n, k, v)
    return n

# pole
mesh_object("Pole", "cylinder", radius=0.06, depth=5.6, location=(-1.4, 0, 0), rotation=(1.5708, 0, 0)).data.materials.append(material("Pole", C["grey"], 0.4, 0.8))

obj = empty_mesh_object("Flag")
t, gin, gout = gn(obj)
grid = node(t, "Grid", {"Size X": 2.8, "Size Y": 4.2, "Vertices X": 29, "Vertices Y": 43})
rot = node(t, "Transform Geometry", {"Geometry": out(node(t, "Triangulate", {"Mesh": out(grid)})), "Rotation": (0, 0, 0)})
x = node(t, "Separate XYZ", {"Vector": out(node(t, "Position"))})
pin = node(t, "Compare", {"A": x.outputs["X"], "B": -1.29}, data_type="FLOAT", operation="LESS_THAN")
# wind: field force varying with noise and time
pos = out(node(t, "Position"))
time = out(node(t, "Scene Time"), "Seconds")
nz = node(t, "Noise Texture", {"Vector": vmath(t, "ADD", pos, xyz(t, 0, fmath(t, "MULTIPLY", time, -1.5))), "Scale": 0.6})
gust = fmath(t, "MULTIPLY", nz.outputs["Fac"], 20.0)
wind = group(t, force_g, {"Force": xyz(t, x=gust, y=0.0)})
cb = node(t, "Combine Bundle"); cb.bundle_items.new("BUNDLE", "Wind")
t.links.new(wind.outputs[0], cb.inputs["Wind"])
cloth = group(t, cloth_g, {"Geometry": out(rot), "Pin Group": pin.outputs[0], "Stretchiness": 1.0, "Bendiness": 0.3, "Effectors": cb.outputs[0]})
mat = material("Flag", C["red"], 0.6); mat.use_backface_culling = False
finish(t, gout, set_material(t, cloth.outputs["Geometry"], mat))
sm = obj.modifiers  # shade smooth via node
# render_anim() (render.animation=True) does not advance the XPBD solver; step with frame_set + still renders.
import tempfile, subprocess, shutil
sc = bpy.context.scene
sc.eevee.taa_render_samples = 16
sc.render.resolution_x, sc.render.resolution_y = ANIM_SIZE
tmp = tempfile.mkdtemp()
for f in range(1, N + 1):
    sc.frame_set(f)
    sc.render.filepath = os.path.join(tmp, f"f_{f:04d}.png")
    bpy.ops.render.render(write_still=True)
dst = os.path.join(IMG_DIR, "xpbd-cloth.webp")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "24", "-i", os.path.join(tmp, "f_%04d.png"),
                "-c:v", "libwebp_anim", "-lossless", "0", "-q:v", "65", "-loop", "0", dst], check=True)
shutil.rmtree(tmp)
print("WROTE", dst, os.path.getsize(dst) // 1024, "KB")
