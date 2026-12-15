"""Shared helpers for the exercise pictures.

Every renders/<id>.py builds one finished exercise with real Geometry Nodes and
renders it to site/img/<id>.webp. Run one with:

    blender -b --factory-startup --python renders/<id>.py

Set PREVIEW=1 to render only a few small frames to $PREVIEW_DIR (default: the
system temp dir) instead of writing the final picture.
"""
import math
import os
import shutil
import subprocess
import sys
import tempfile

import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_DIR = os.path.join(ROOT, "site", "img")
ASSETS = os.path.join(ROOT, "assets")
PREVIEW = os.environ.get("PREVIEW") == "1"
PREVIEW_DIR = os.environ.get("PREVIEW_DIR", tempfile.gettempdir())

STILL_SIZE = (960, 600)
ANIM_SIZE = (640, 400)

# One palette for every picture, so the site looks like one set.
C = {
    "orange": (0.90, 0.33, 0.04),
    "teal": (0.03, 0.50, 0.45),
    "blue": (0.10, 0.30, 0.80),
    "purple": (0.40, 0.18, 0.70),
    "yellow": (0.95, 0.70, 0.10),
    "red": (0.80, 0.08, 0.06),
    "green": (0.18, 0.45, 0.10),
    "white": (0.80, 0.80, 0.78),
    "grey": (0.30, 0.30, 0.32),
    "dark": (0.035, 0.038, 0.045),
    "brown": (0.28, 0.15, 0.07),
}


# ---------------------------------------------------------------- scene

def reset(frames=(1, 72), fps=24):
    """Empty scene with EEVEE, soft studio lighting and a dark background."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = 32
    s.render.fps = fps
    s.frame_start, s.frame_end = frames
    s.frame_set(frames[0])
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"

    world = bpy.data.worlds.new("World")
    s.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*C["dark"], 1)
    bg.inputs["Strength"].default_value = 1.0

    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 3.0
    sun.angle = math.radians(8)
    o = bpy.data.objects.new("Sun", sun)
    o.rotation_euler = (math.radians(50), math.radians(10), math.radians(35))
    s.collection.objects.link(o)

    fill = bpy.data.lights.new("Fill", "SUN")
    fill.energy = 0.8
    o = bpy.data.objects.new("Fill", fill)
    o.rotation_euler = (math.radians(-60), 0, math.radians(-120))
    s.collection.objects.link(o)
    return s


def camera(location, target=(0, 0, 0), lens=50, ortho=None):
    cam = bpy.data.cameras.new("Camera")
    cam.lens = lens
    cam.clip_end = 1000
    if ortho:
        cam.type = "ORTHO"
        cam.ortho_scale = ortho
    o = bpy.data.objects.new("Camera", cam)
    bpy.context.scene.collection.objects.link(o)
    o.location = location
    look_at(o, target)
    bpy.context.scene.camera = o
    return o


def look_at(obj, target):
    d = Vector(target) - Vector(obj.location)
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def ground(size=60, color=None, z=0.0):
    """Large plane that catches shadows."""
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z))
    g = bpy.context.object
    g.name = "Ground"
    g.data.materials.append(material("Ground", color or (0.09, 0.095, 0.11), roughness=0.9))
    return g


def empty(name, location=(0, 0, 0)):
    o = bpy.data.objects.new(name, None)
    o.location = location
    bpy.context.scene.collection.objects.link(o)
    return o


def mesh_object(name, primitive="cube", **kw):
    """Add a primitive: cube, plane, uv_sphere, ico_sphere, cylinder, cone, monkey, torus, grid."""
    getattr(bpy.ops.mesh, f"primitive_{primitive}_add")(**kw)
    o = bpy.context.object
    o.name = name
    return o


def empty_mesh_object(name="GN"):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name))
    bpy.context.scene.collection.objects.link(o)
    return o


# ---------------------------------------------------------------- materials

def material(name, color, roughness=0.5, metallic=0.0, emission=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = roughness
    b.inputs["Metallic"].default_value = metallic
    if emission:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emission
    m.diffuse_color = (*color, 1)
    return m


def attr_material(name, attr, stops, roughness=0.5, emission=0.0, attr_type="GEOMETRY"):
    """Material that colors by a float attribute through a color ramp.

    stops: [(position, (r, g, b)), ...]. attr_type "INSTANCER" reads per-instance attributes.
    """
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = roughness
    a = nt.nodes.new("ShaderNodeAttribute")
    a.attribute_name = attr
    a.attribute_type = attr_type
    r = nt.nodes.new("ShaderNodeValToRGB")
    els = r.color_ramp.elements
    els[0].position, els[0].color = stops[0][0], (*stops[0][1], 1)
    els[1].position, els[1].color = stops[-1][0], (*stops[-1][1], 1)
    for pos, col in stops[1:-1]:
        e = els.new(pos)
        e.color = (*col, 1)
    nt.links.new(a.outputs["Fac"], r.inputs["Fac"])
    nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    if emission:
        nt.links.new(r.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emission
    return m


def color_attr_material(name, attr, roughness=0.5, attr_type="GEOMETRY", emission=0.0):
    """Material whose base color is a stored color/vector attribute."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = roughness
    a = nt.nodes.new("ShaderNodeAttribute")
    a.attribute_name = attr
    a.attribute_type = attr_type
    nt.links.new(a.outputs["Color"], b.inputs["Base Color"])
    if emission:
        nt.links.new(a.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emission
    return m


# ---------------------------------------------------------------- geometry nodes

_LABELS = None


def _label_map():
    """Map node labels as shown in Blender ('Instance on Points') to bl_idname."""
    global _LABELS
    if _LABELS is None:
        _LABELS = {}
        t = bpy.data.node_groups.new("_labels", "GeometryNodeTree")
        for name in dir(bpy.types):
            cls = getattr(bpy.types, name)
            try:
                if not issubclass(cls, bpy.types.Node) or cls is bpy.types.Node:
                    continue
                n = t.nodes.new(name)
            except Exception:
                continue
            # Some labels exist twice (Image Texture: shader and geometry); prefer the geometry node.
            if n.bl_label not in _LABELS or name.startswith("GeometryNode"):
                _LABELS[n.bl_label] = name
            t.nodes.remove(n)
        bpy.data.node_groups.remove(t)
    return _LABELS


def gn(obj, name=None):
    """Add a Geometry Nodes modifier with a fresh tree. Returns (tree, group_input, group_output)."""
    tree = bpy.data.node_groups.new(name or f"{obj.name} Nodes", "GeometryNodeTree")
    tree.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    tree.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    gin = tree.nodes.new("NodeGroupInput")
    gout = tree.nodes.new("NodeGroupOutput")
    mod = obj.modifiers.new("GeometryNodes", "NODES")
    mod.node_group = tree
    return tree, gin, gout


def node(tree, kind, inputs=None, **props):
    """Add a node by label ('Set Position') or bl_idname.

    inputs: {socket name or index: constant or output socket}. Sockets get linked,
    constants are set as default values. props are set as node properties
    (for example data_type='FLOAT_VECTOR', operation='MULTIPLY').
    """
    idname = _label_map().get(kind, kind)
    n = tree.nodes.new(idname)
    for k, v in props.items():
        setattr(n, k, v)
    for k, v in (inputs or {}).items():
        set_input(tree, n, k, v)
    return n


def set_input(tree, n, key, value):
    s = _find(n.inputs, key)
    if isinstance(value, bpy.types.NodeSocket):
        tree.links.new(value, s)
    else:
        s.default_value = value


def _find(sockets, key):
    if isinstance(key, int):
        return sockets[key]
    for s in sockets:  # first *enabled* socket with this name (Math, Switch... reuse names)
        if s.name == key and s.enabled:
            return s
    raise KeyError(f"no socket {key!r} in {[s.name for s in sockets]}")


def out(n, key=0):
    """Output socket by name or index (first enabled match)."""
    return _find(n.outputs, key)


def link(tree, a, b):
    tree.links.new(a, b)


def fmath(tree, op, a, b=None, c=None):
    """Float Math node. a/b/c: constants or sockets. Returns the output socket."""
    n = node(tree, "Math", operation=op)
    for i, v in enumerate((a, b, c)):
        if v is not None:
            set_input(tree, n, i, v)
    return n.outputs[0]


def vmath(tree, op, a, b=None, scale=None):
    """Vector Math node. Returns its first enabled output (Vector, or Value for LENGTH/DOT/DISTANCE)."""
    n = node(tree, "Vector Math", operation=op)
    if a is not None:
        set_input(tree, n, 0, a)
    if b is not None:
        set_input(tree, n, 1, b)
    if scale is not None:
        set_input(tree, n, "Scale", scale)
    return next(s for s in n.outputs if s.enabled)


def xyz(tree, x=0.0, y=0.0, z=0.0):
    """Combine XYZ. Returns the vector socket."""
    return node(tree, "Combine XYZ", {"X": x, "Y": y, "Z": z}).outputs[0]


def zone(tree, kind):
    """Paired zone nodes. kind: 'Repeat', 'Simulation', 'For Each Geometry Element', 'Closure'."""
    i = node(tree, f"{kind} Input")
    o = node(tree, f"{kind} Output")
    i.pair_with_output(o)
    return i, o


def set_material(tree, geo_socket, mat, selection=None):
    n = node(tree, "Set Material", {"Geometry": geo_socket})
    n.inputs["Material"].default_value = mat
    if selection is not None:
        set_input(tree, n, "Selection", selection)
    return n.outputs[0]


def finish(tree, gout, geo_socket):
    tree.links.new(geo_socket, gout.inputs[0])


# ---------------------------------------------------------------- render

def _encode_still(png, dst):
    subprocess.run(["magick", png, "-quality", "82", dst], check=True)


def render_still(ex_id, size=STILL_SIZE, frame=None):
    s = bpy.context.scene
    if frame is not None:
        s.frame_set(frame)
    if PREVIEW:
        s.render.resolution_x, s.render.resolution_y = size[0] // 2, size[1] // 2
        s.render.filepath = os.path.join(PREVIEW_DIR, f"{ex_id}.png")
        bpy.ops.render.render(write_still=True)
        print("PREVIEW", s.render.filepath)
        return
    s.render.resolution_x, s.render.resolution_y = size
    tmp = tempfile.mkdtemp()
    s.render.filepath = os.path.join(tmp, "still.png")
    bpy.ops.render.render(write_still=True)
    os.makedirs(IMG_DIR, exist_ok=True)
    dst = os.path.join(IMG_DIR, f"{ex_id}.webp")
    _encode_still(s.render.filepath, dst)
    shutil.rmtree(tmp)
    print("WROTE", dst, os.path.getsize(dst) // 1024, "KB")


def render_anim(ex_id, size=ANIM_SIZE, samples=16):
    """Render frame_start..frame_end and encode a looping animated WebP.

    Renders frame by frame with frame_set: render(animation=True) in background
    mode does not advance Simulation zones.
    """
    s = bpy.context.scene
    s.eevee.taa_render_samples = samples
    if PREVIEW:
        s.render.resolution_x, s.render.resolution_y = size[0] // 2, size[1] // 2
        s.render.image_settings.file_format = "PNG"
        picks = {s.frame_start, (s.frame_start + s.frame_end) // 2, s.frame_end}
        for f in range(s.frame_start, s.frame_end + 1):
            s.frame_set(f)  # step every frame so simulations advance
            if f in picks:
                s.render.filepath = os.path.join(PREVIEW_DIR, f"{ex_id}_{f:04d}.png")
                bpy.ops.render.render(write_still=True)
                print("PREVIEW", s.render.filepath)
        return
    s.render.resolution_x, s.render.resolution_y = size
    s.render.image_settings.file_format = "PNG"
    tmp = tempfile.mkdtemp()
    for f in range(s.frame_start, s.frame_end + 1):
        s.frame_set(f)
        s.render.filepath = os.path.join(tmp, f"f_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
    os.makedirs(IMG_DIR, exist_ok=True)
    dst = os.path.join(IMG_DIR, f"{ex_id}.webp")
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(s.render.fps),
         "-start_number", str(s.frame_start), "-i", os.path.join(tmp, "f_%04d.png"),
         "-c:v", "libwebp_anim", "-lossless", "0", "-q:v", "65", "-loop", "0", dst],
        check=True,
    )
    shutil.rmtree(tmp)
    print("WROTE", dst, os.path.getsize(dst) // 1024, "KB")
