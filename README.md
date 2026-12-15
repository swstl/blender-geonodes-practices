# Blender Geometry Nodes practices

Practice exercises for Blender Geometry Nodes, in the style of the bouncing ball and pendulum exercises
for animation. They are sorted into tiers, from the first node up to simulations. Each exercise has a
picture of the goal, the nodes to look up, search terms for tutorials, hints and a stretch goal.

Live: https://geonodes.swstl.no (also https://geonodes.dogfetus.no)

## Layout

- `site/`: the static website (`index.html`, the exercise text in `data.js`, pictures in `img/`).
- `renders/`: one Blender script per exercise. Each script builds the finished exercise with real
  Geometry Nodes and renders `site/img/<id>.webp`. Shared helpers are in `renders/common.py`.
- `assets/`: sample files that some exercises use (pixel-art image, CSV data, sound).

## Add an exercise

1. Add an entry to a tier in `site/data.js`.
2. Write `renders/<id>.py` (copy `renders/cube-wave.py`).
3. Render it:

   ```sh
   blender -b --factory-startup --python renders/<id>.py
   ```

   Set `PREVIEW=1` to render a few small frames to the temp folder instead of the final picture.
   Rendering needs `ffmpeg` (with libwebp) and ImageMagick (`magick`).

## Deploy

Pushing to `main` redeploys the site automatically: Dokploy builds the `Dockerfile` (nginx serving `site/`).
