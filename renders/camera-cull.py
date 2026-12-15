"""Forest scatter culled to the view wedge of a camera (and thinned with distance)."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
reset(frames=(1, 1))
camera((0, -6, 68), (0, 9, 0), lens=26)           # picture camera
# the camera whose view we cull against (not the render camera), drawn as a small yellow cone
cc = bpy.data.objects.new("CullCam", bpy.data.cameras.new("CullCam"))
bpy.context.scene.collection.objects.link(cc)
cc.location = (0, -14, 1.5); cc.rotation_euler = (math.pi / 2, 0, 0)
LENS, SENSOR = cc.data.lens, cc.data.sensor_width
tan_half = (SENSOR / 2) / LENS
marker = mesh_object("Marker", "cone", vertices=4, radius1=1.4, depth=2.5, location=(0, -14.6, 1.5), rotation=(-math.pi / 2, 0, math.pi / 4))
marker.data.materials.append(material("Cam", C["yellow"], 0.4, emission=1.0))
ground(80, color=(0.05, 0.075, 0.05))

obj = empty_mesh_object("Forest")
t, gin, gout = gn(obj)
plane = node(t, "Grid", {"Size X": 70, "Size Y": 70, "Vertices X": 2, "Vertices Y": 2})
pts = node(t, "Distribute Points on Faces", {"Mesh": out(plane), "Density": 1.4, "Seed": 5}, distribute_method="RANDOM")
oi = node(t, "Object Info", {"Object": cc}, transform_space="ORIGINAL")
inv = node(t, "Invert Matrix", {"Matrix": out(oi, "Transform")})
pc = node(t, "Transform Point", {"Vector": out(node(t, "Position")), "Transform": out(inv)})
sp = node(t, "Separate XYZ", {"Vector": out(pc)})
depth = fmath(t, "MULTIPLY", out(sp, "Z"), -1)
inside = fmath(t, "LESS_THAN", fmath(t, "ABSOLUTE", out(sp, "X")), fmath(t, "MULTIPLY", depth, tan_half))
ahead = fmath(t, "GREATER_THAN", depth, 0.5)
keep_p = fmath(t, "MAXIMUM", fmath(t, "SUBTRACT", 1.15, fmath(t, "DIVIDE", depth, 38)), 0.12)
r = out(node(t, "Random Value", {"Min": 0.0, "Max": 1.0, "Seed": 9}, data_type="FLOAT"), "Value")
keep = fmath(t, "MULTIPLY", fmath(t, "MULTIPLY", inside, ahead), fmath(t, "LESS_THAN", r, keep_p))
dele = node(t, "Delete Geometry", {"Geometry": out(pts, "Points"), "Selection": fmath(t, "SUBTRACT", 1, keep)}, domain="POINT")
# tree = cone crown + trunk
crown = node(t, "Transform Geometry", {"Geometry": out(node(t, "Cone", {"Radius Bottom": 0.7, "Depth": 2.2, "Vertices": 7}), "Mesh"), "Translation": (0, 0, 1.6)})
trunk = node(t, "Transform Geometry", {"Geometry": out(node(t, "Cylinder", {"Radius": 0.12, "Depth": 0.6, "Vertices": 6}), "Mesh"), "Translation": (0, 0, 0.3)})
tc = set_material(t, out(crown), material("Leaf", C["green"], 0.7))
tt = set_material(t, out(trunk), material("Trunk", C["brown"], 0.8))
tj = node(t, "Join Geometry"); link(t, tc, tj.inputs[0]); link(t, tt, tj.inputs[0])
sc = out(node(t, "Random Value", {"Min": 0.8, "Max": 1.5, "Seed": 4}, data_type="FLOAT"), "Value")
rz = xyz(t, z=out(node(t, "Random Value", {"Min": 0.0, "Max": 6.28, "Seed": 2}, data_type="FLOAT"), "Value"))
inst = node(t, "Instance on Points", {"Points": out(dele), "Instance": out(tj), "Rotation": rz, "Scale": vmath(t, "SCALE", (1, 1, 1), scale=sc)})
finish(t, gout, out(inst))
render_still("camera-cull")
