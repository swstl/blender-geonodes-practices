# Renders

- Installed Blender is 5.3.1 (Steam), although the global CLAUDE.md says 5.2. EEVEE renders headless with `-b` (GPU works); a 48-frame 640x400 animation takes about 5 s.
- `renders/common.py` defines `fmath` (Math node helper), not `math`: a helper named `math` shadowed the `math` module and broke `reset()`.
- Check node labels and socket names for this Blender version by instantiating every `bpy.types.Node` subclass in a GeometryNodeTree (see `_label_map` in common.py). In 5.3, no geometry node is behind an experimental flag.
- Final pictures: stills go through magick to webp (q82), animations through ffmpeg `libwebp_anim` (q65). 48-frame animations come out at about 0.5 MB.
- Blender 5.3 API gotchas: Curve to Mesh ignores curve radius unless a Radius node feeds its Scale input. Set modifier inputs with `mod.properties.inputs.<identifier>.value` (`mod[id] = x` raises TypeError). Enum sockets (String to Curves Align X, Set Curve Normal Mode) take display names like "Center". Rotation sockets take a 3-value Euler.
- Grid vertex indices run along Y first: index = x * vertices_y + y.
- Multi-input sockets (Join Geometry, Join Strings): `node(..., {0: a, 1: b})` overwrites. Link each one with `link()`. Join Strings joins in reverse link order.
- Animated WebP frames are sub-rectangles. To inspect one frame: `magick in.webp -coalesce -delete 0-29 -delete 1--1 out.png`.
- Simulation zones and the XPBD cloth asset only advance when frames are stepped with `frame_set`. `render_anim` now renders frame by frame for that reason (fixed 2026-12-15).
- Socket names differ per node: Extrude Mesh, Mesh Bevel and Set Shade Smooth take "Mesh", Scale Elements and Set Position take "Geometry". The Noise Texture output is "Factor". Delete Geometry domain, Curve to Points mode and Menu Switch data_type are node properties.
- Zone API: Repeat Input socket 0 is Iterations (Geometry is 1), so link by name. For Each extra inputs are created on the OUTPUT node (`input_items.new`). Rasterize Points needs `rasterize_items.new("Density")` (name only). Sample Grid's data_type is 'VECTOR', not 'FLOAT_VECTOR'.
