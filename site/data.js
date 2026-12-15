// Exercise data. One tier = one group of practices. Each exercise:
//   id      -> picture is img/<id>.webp (rendered by renders/<id>.py)
//   goal    -> what the finished result looks like
//   learn   -> the concepts this exercise teaches
//   nodes   -> node names exactly as Blender 5.3 shows them (each links to the manual)
//   search  -> search phrases that find tutorials (each links to a YouTube search)
//   hints   -> open one at a time, only when stuck
//   stretch -> extra goal once the main goal works
//   refs    -> optional [label, url] pairs: places where someone built it (Tier 9)
// Node names were checked against Blender 5.3.1.

const TIERS = [
  {
    id: "t0",
    name: "Tier 0 · Orientation",
    blurb:
      "Learn your way around before you build anything. You learn what a Geometry Nodes modifier is, how data moves through the graph, and how to see what is inside the geometry.",
    concepts: ["Modifier & node group", "Group Input / Output", "Spreadsheet", "Domains", "Attributes"],
    exercises: [
      {
        id: "hello-modifier",
        title: "Hello, modifier",
        goal:
          "One node group, three objects. Each object uses the same group with different modifier settings: one is tall and twisted, one is flat and wide, one is small and tilted. Size, rotation and position are sliders in the modifier panel.",
        learn: ["Adding a Geometry Nodes modifier", "Exposing inputs to the modifier panel", "Reusing one node group on many objects"],
        nodes: ["Group Input", "Group Output", "Transform Geometry", "Cube", "Switch"],
        search: ["blender geometry nodes for beginners", "geometry nodes group input modifier panel", "geometry nodes expose input"],
        hints: [
          "Open the Geometry Nodes workspace, select an object and press New in the node editor. You get Group Input → Group Output.",
          "Put a Transform Geometry node in the middle. Drag its Translation / Rotation / Scale sockets onto the empty socket of Group Input. They now show up in the modifier panel.",
          "On the other objects, add a Geometry Nodes modifier and pick the same node group from the dropdown. Each modifier has its own slider values.",
        ],
        stretch: "Add a boolean input 'Use Sphere' and a Switch node that swaps the incoming mesh for a UV Sphere.",
      },
      {
        id: "spreadsheet-detective",
        title: "Spreadsheet detective",
        goal:
          "A 10×10 grid whose points are colored by their index: dark at index 0, bright at the last index. Find out in which corner the grid starts and in which direction it counts.",
        learn: ["Viewer node + Spreadsheet editor", "Domains: point, edge, face, face corner, instance", "The Index field", "Storing an attribute and reading it in a material"],
        nodes: ["Grid", "Index", "Viewer", "Math", "Store Named Attribute", "Domain Size"],
        search: ["geometry nodes spreadsheet viewer node", "geometry nodes domains explained", "geometry nodes store named attribute shader"],
        hints: [
          "Ctrl+Shift+Click a node to connect it to a Viewer. The Spreadsheet editor (left of the Geometry Nodes workspace) shows every value.",
          "Index ÷ (count − 1) gives 0 → 1. Domain Size (Point Count output) tells you the count.",
          "Store Named Attribute (type Float, domain Point, name 'idx'). In the material, an Attribute node with name 'idx' reads it.",
        ],
        stretch: "Store the same index on the Face domain instead. How many values are there now, and why is the coloring blocky?",
      },
    ],
  },
  {
    id: "t1",
    name: "Tier 1 · Instances & transforms",
    blurb:
      "These are the 'bouncing ball' exercises of Geometry Nodes. Put copies of things on points, move and rotate them, and drive them with simple math.",
    concepts: ["Points", "Instances vs. real geometry", "Random Value", "Rotation", "Scene Time"],
    exercises: [
      {
        id: "cube-wave",
        title: "Cube grid wave",
        anim: true,
        goal:
          "A 20×20 grid of cubes. A sine wave rolls outward from the center, so the cubes bob up and down in rings, like ripples in a pond. It loops forever.",
        learn: ["Instance on Points", "Fields: one value per point", "Animating with Scene Time", "Distance from center with Vector Math"],
        nodes: ["Grid", "Instance on Points", "Cube", "Position", "Vector Math", "Math", "Scene Time", "Set Position", "Combine XYZ"],
        search: ["geometry nodes wave animation cubes", "geometry nodes scene time animation", "geometry nodes ripple effect"],
        hints: [
          "Grid → Instance on Points with a small Cube as the instance. Scale the cube down so there are gaps.",
          "Before instancing, move the grid points: Set Position with an Offset of (0, 0, wave).",
          "wave = sin(distance × frequency − time × speed) × height. Distance = Vector Math Length of Position. Time = Scene Time Seconds.",
        ],
        stretch: "Scale the cubes with the wave instead of moving them, or start the ripple at an Empty's position (Object Info).",
      },
      {
        id: "rock-scatter",
        title: "Rock scatter",
        goal:
          "Rocks of different shapes and sizes spread over a ground plane, randomly rotated, with no two rocks overlapping. A Seed slider gives a new layout.",
        learn: ["Distribute Points on Faces (Poisson Disk)", "Picking random instances from a collection", "Random Value for rotation and scale"],
        nodes: ["Distribute Points on Faces", "Instance on Points", "Collection Info", "Random Value", "Realize Instances"],
        search: ["geometry nodes scatter rocks", "geometry nodes collection info pick instance", "poisson disk geometry nodes"],
        hints: [
          "Set Distribute Points on Faces to Poisson Disk and raise Distance Min. Points now keep a minimum distance from each other.",
          "Put your rocks in a collection. In Collection Info, turn on Separate Children and Reset Children. In Instance on Points, turn on Pick Instance.",
          "Random Value (Vector) from (0,0,0) to (0,0,6.28) for Rotation. A second Random Value (Float) for Scale.",
        ],
        stretch: "Use fewer rocks on steep parts: compare Normal Z against a threshold and use the result as the Selection.",
      },
      {
        id: "fence-curve",
        title: "Fence along a curve",
        goal:
          "Draw any curve and get a fence: a post every ~1 m, two rails that follow the curve, and posts that turn with the curve.",
        learn: ["Curve to Points (Length mode)", "Rotation that follows a curve", "Sweeping a profile with Curve to Mesh"],
        nodes: ["Curve to Points", "Instance on Points", "Curve to Mesh", "Quadrilateral", "Transform Geometry", "Join Geometry", "Endpoint Selection", "Align Rotation to Vector"],
        search: ["geometry nodes fence along curve", "geometry nodes curve to points rotation", "geometry nodes curve to mesh profile"],
        hints: [
          "Curve to Points in Length mode puts a point every N meters. Its Rotation output follows the curve normal, which tips posts over on a flat curve. Instead, feed its Tangent into Align Rotation to Vector (Axis X) and use that as the Rotation: posts stay upright and turn with the curve.",
          "Rails: Curve to Mesh with a small Quadrilateral as the Profile Curve. Use Transform Geometry to move a copy up for the second rail.",
          "Join the posts and both rails with Join Geometry.",
        ],
        stretch: "Put a bigger gate post at both ends with Endpoint Selection.",
      },
      {
        id: "spiral-stairs",
        title: "Spiral staircase",
        goal:
          "Steps that rise and rotate around a central column. Inputs: step count, height per step, number of turns. Change the count and the stairs rebuild.",
        learn: ["Building with the Index", "Turning a count into angles", "Offsetting an instance's pivot"],
        nodes: ["Mesh Line", "Index", "Math", "Combine XYZ", "Instance on Points", "Cube", "Cylinder", "Transform Geometry", "Realize Instances"],
        search: ["geometry nodes spiral staircase", "geometry nodes index rotation", "procedural stairs geometry nodes"],
        hints: [
          "Mesh Line: Count = steps, Offset = (0, 0, rise). Every point is one step at the right height.",
          "Rotation Z = Index × (2π × turns ÷ steps). Feed it through Combine XYZ into Rotation.",
          "Move the step box sideways with Transform Geometry before instancing, so it rotates around the column and not around its own center.",
        ],
        stretch: "Add a handrail: a Spiral curve with the same turns and height, swept with Curve to Mesh.",
      },
      {
        id: "clock-face",
        title: "Clock face",
        anim: true,
        goal:
          "60 tick marks around a circle, all pointing at the center. Every 5th tick is longer and thicker. Three hands rotate in real time.",
        learn: ["Radial arrays", "Compare + Switch per instance", "Modulo patterns", "Rotations from time"],
        nodes: ["Mesh Circle", "Instance on Points", "Index", "Math", "Compare", "Switch", "Align Rotation to Vector", "Position", "Scene Time"],
        search: ["geometry nodes radial array", "geometry nodes align rotation to vector", "geometry nodes clock"],
        hints: [
          "Mesh Circle with 60 vertices gives the points. Align Rotation to Vector with Position as the Vector points each tick at the center (pick which axis to align with the node's Axis setting).",
          "Index modulo 5 equals 0 → Compare → Switch between two scales.",
          "Seconds hand angle = Scene Time Seconds × (2π ÷ 60).",
        ],
        stretch: "Add numbers 1-12 with String to Curves and Value to String.",
      },
      {
        id: "bookshelf",
        title: "Bookshelf filler",
        goal:
          "Books of random width, height and color, packed tightly side by side on a shelf with no gaps and no overlaps. Books stop where the shelf ends.",
        learn: ["Accumulate Field (running total): one of the most useful nodes", "Packing things by their size", "Deleting what does not fit"],
        nodes: ["Mesh Line", "Random Value", "Accumulate Field", "Set Position", "Instance on Points", "Cube", "Delete Geometry", "Store Named Attribute"],
        search: ["geometry nodes accumulate field", "geometry nodes bookshelf", "geometry nodes pack objects"],
        hints: [
          "Give each point a random width. Accumulate Field of those widths gives each book's position along the shelf. Use Leading or Trailing and subtract half the width.",
          "Instance a cube of size 1 and set Scale to (width, depth, height) per point.",
          "Delete Geometry where the total (Trailing) is larger than the shelf length.",
        ],
        stretch: "Make 1 in 10 books lean against its neighbour (rotation around Y and a shifted position).",
      },
    ],
  },
  {
    id: "t2",
    name: "Tier 2 · Fields & attributes",
    blurb:
      "This tier is the hardest to get past. Fields are values that are worked out for each element: each point, face or instance. Learn when a value is the same for all elements and when it differs per element, and how to store a value and read it later in a shader.",
    concepts: ["Fields", "Capture Attribute", "Domains & interpolation", "Textures as fields", "Strings"],
    exercises: [
      {
        id: "proximity-bloom",
        title: "Proximity bloom",
        anim: true,
        goal:
          "A field of small spheres. When an Empty passes through, the spheres near it swell up and change color, then shrink back after it has passed.",
        learn: ["Object Info as an input", "Distance as a field", "Map Range + Float Curve for falloff"],
        nodes: ["Object Info", "Position", "Vector Math", "Map Range", "Float Curve", "Instance on Points", "Store Named Attribute"],
        search: ["geometry nodes proximity effect", "geometry nodes object info distance", "geometry nodes map range falloff"],
        hints: [
          "Drag the Empty into the node editor to get an Object Info node. Use its Location.",
          "Vector Math Distance between Position and that location → Map Range (0..radius → 1..0) → Float Curve for a nice shape.",
          "Use the result as instance Scale, and store it as an attribute to drive the color.",
        ],
        stretch: "Use Geometry Proximity to react to a whole mesh (for example a rolling ball) instead of a single point.",
      },
      {
        id: "noise-terrain",
        title: "Noise terrain",
        goal:
          "A flat grid that becomes rolling hills. Low ground is green, slopes are rocky brown and peaks are white snow. Color comes from height and steepness.",
        learn: ["Textures as fields", "Displacing with Set Position", "Passing attributes to the material"],
        nodes: ["Grid", "Noise Texture", "Position", "Set Position", "Separate XYZ", "Normal", "Store Named Attribute", "Set Shade Smooth"],
        search: ["geometry nodes terrain", "geometry nodes noise displacement", "geometry nodes attribute to shader color ramp"],
        hints: [
          "Subdivide the Grid a lot (200×200). Noise Texture with Vector = Position × scale.",
          "Set Position Offset = (0, 0, noise × height). Subtract 0.5 first so it goes up and down.",
          "Store 'height' (Position Z) and 'slope' (Normal Z) after displacing. In the material use Attribute nodes → Color Ramp → mix.",
        ],
        stretch: "Add a flat water level: Math Maximum keeps everything at or above a height.",
      },
      {
        id: "painted-grass",
        title: "Paint where grass grows",
        goal:
          "Weight paint a shape (for example a path or a letter) on a plane, and grass grows only there. More weight means denser grass. The blades have random height and lean.",
        learn: ["Vertex groups are attributes", "Density as a field", "Reading the original mesh's data"],
        nodes: ["Named Attribute", "Distribute Points on Faces", "Instance on Points", "Cone", "Random Value", "Math"],
        search: ["geometry nodes vertex group density", "geometry nodes weight paint scatter", "geometry nodes grass"],
        hints: [
          "Named Attribute (Float) with the vertex group's name reads the weights.",
          "Multiply the weight into Distribute Points on Faces' Density. A density of 0 means no points.",
          "Blades: a thin Cone. Random Value for scale Z and a small random rotation around X/Y.",
        ],
        stretch: "Add a second vertex group for flowers and use the inverted weight for pebbles.",
      },
      {
        id: "growing-vine",
        title: "Growing vine",
        anim: true,
        goal:
          "A tube grows along a hand-drawn curve from start to end. Its tip is tapered and leaves pop up along the part that has already grown.",
        learn: ["Trim Curve", "Spline Parameter (0 → 1 along the curve)", "Radius tapering", "Selecting by a moving threshold"],
        nodes: ["Trim Curve", "Scene Time", "Map Range", "Spline Parameter", "Set Curve Radius", "Radius", "Float Curve", "Curve to Mesh", "Curve Circle", "Curve to Points", "Instance on Points", "Delete Geometry"],
        search: ["geometry nodes growing curve", "geometry nodes trim curve animation", "geometry nodes ivy growth"],
        hints: [
          "Trim Curve End (factor) = Scene Time mapped from frames to 0..1.",
          "After trimming, Set Curve Radius with a Float Curve of Spline Parameter Factor tapers the tip. Curve to Mesh only uses that radius when you plug a Radius node into its Scale input.",
          "Leaves: Curve to Points on the trimmed curve (Count mode), keep every 2nd or 3rd point with Index modulo, and instance a flat leaf mesh using the Rotation output. Spin each leaf with Rotate Instances (Index × 2.4). Spline Parameter does not work on those points: use Index ÷ count instead.",
        ],
        stretch: "Grow 5 vines from one start point, each with random wiggles from a Noise Texture.",
      },
      {
        id: "disintegrate",
        title: "Disintegrate",
        anim: true,
        goal:
          "A mesh (Suzanne) breaks apart into its faces, from bottom to top. Each face shrinks, drifts upward and fades away like ash.",
        learn: ["Split Edges to get separate faces", "Capture Attribute on the Face domain", "Moving whole faces as one piece", "Progress values with a moving threshold"],
        nodes: ["Split Edges", "Capture Attribute", "Position", "Map Range", "Scale Elements", "Set Position", "Random Value", "Scene Time", "Delete Geometry"],
        search: ["geometry nodes disintegrate", "geometry nodes dissolve effect", "geometry nodes capture attribute face"],
        hints: [
          "Split Edges first, so faces no longer share vertices.",
          "Capture Attribute on the Face domain: capture Position Z. Every corner of a face now gets the face center's height.",
          "progress = Map Range(height − sweep). Scale Elements (Face domain) by 1 − progress; Set Position offset = progress × (up + random). Capture the random value on the Face domain too, so every corner of a face moves the same way.",
        ],
        stretch: "Store 'progress' and make the faces glow orange just as they start to break off (emission in the material).",
      },
      {
        id: "typewriter",
        title: "Typewriter text",
        anim: true,
        goal:
          "Text appears one letter at a time. Each new letter drops in and bounces slightly before it settles.",
        learn: ["Strings in Geometry Nodes", "String to Curves gives one instance per letter", "Delaying an animation by Index"],
        nodes: ["String", "String to Curves", "Fill Curve", "Extrude Mesh", "Index", "Scene Time", "Map Range", "Float Curve", "Translate Instances", "Scale Instances", "Realize Instances"],
        search: ["geometry nodes text animation", "geometry nodes string to curves", "geometry nodes typewriter"],
        hints: [
          "String to Curves outputs instances, one per character. Index tells you which letter it is.",
          "local_t = time − Index × delay. Map Range local_t to 0..1, then a Float Curve with an overshoot shapes the bounce, for example points (0, 0), (0.45, 1.25), (0.7, 0.92), (1, 1).",
          "Scale Instances by that value (0 = hidden) and Translate Instances by (1 − value) × a few units along the up axis. String to Curves lies flat in XY: rotate the object 90° around X to stand the text up (up is then local Y).",
        ],
        stretch: "Show a live counter with Format String: 'Frame {}'.",
      },
      {
        id: "twist-capture",
        title: "Twist & remember",
        goal:
          "A tall striped column, twisted like a candy cane. The stripes twist with the mesh, because the color comes from the original position before the twist.",
        learn: ["Order of evaluation", "Capture Attribute to keep a value from before a change", "Vector Rotate"],
        nodes: ["Cylinder", "Position", "Capture Attribute", "Separate XYZ", "Vector Rotate", "Set Position", "Wave Texture", "Store Named Attribute"],
        search: ["geometry nodes capture attribute explained", "geometry nodes twist", "geometry nodes vector rotate"],
        hints: [
          "Twist: Set Position with Position = Vector Rotate(Position, axis Z, angle = Z × amount).",
          "Without capturing, a stripe pattern made after the twist stays straight. Capture Position before the twist and use the captured value after, for example in a Wave Texture (Bands, direction X, scale about 1).",
          "Store the stripe value as an attribute and color it in the material.",
        ],
        stretch: "Bend the column instead of twisting it (rotate around Y by an angle that depends on Z).",
      },
    ],
  },
  {
    id: "t3",
    name: "Tier 3 · Procedural modeling",
    blurb:
      "Build real objects from parameters: walls, buildings, cables, roads. Here you learn mesh operations (extrude, bevel, boolean) and how to give a node group a clean modifier panel.",
    concepts: ["Extrude / Scale Elements", "Mesh Bevel", "Selections", "Menu Switch", "For Each Element zone"],
    exercises: [
      {
        id: "brick-wall",
        title: "Brick wall",
        goal:
          "A wall in running bond: every other row is shifted half a brick. Bricks have slightly random sizes and angles and rounded edges. Inputs: wall length, height, brick size.",
        learn: ["Rows and columns from Index", "Alternating patterns with modulo", "Mesh Bevel on instances"],
        nodes: ["Grid", "Index", "Math", "Set Position", "Instance on Points", "Cube", "Random Value", "Mesh Bevel", "Realize Instances"],
        search: ["geometry nodes brick wall", "geometry nodes offset every other row", "geometry nodes mesh bevel"],
        hints: [
          "Use a Grid on its side (rotate it upright). A Grid counts its points along Y first, so row = Index mod (Vertices Y).",
          "If row modulo 2 = 1, add half a brick width to X.",
          "Bevel the brick before instancing: the bevel is computed once, not hundreds of times. Set Mesh Bevel's Affect Kind to Edges and keep the offset small.",
        ],
        stretch: "Cut a window hole: delete points inside a rectangle (two Compare nodes, combined with Boolean Math).",
      },
      {
        id: "building",
        title: "Building generator",
        goal:
          "A box building with N floors. Every floor has a row of inset windows on all four sides, there is a ledge between floors and a flat roof with a rim. Inputs: floors, width, depth.",
        learn: ["Selecting faces by Normal", "Extrude Mesh (Individual)", "Scale Elements", "Combining parts with Join Geometry"],
        nodes: ["Grid", "Cube", "Normal", "Compare", "Extrude Mesh", "Scale Elements", "Mesh Bevel", "Transform Geometry", "Join Geometry", "Subdivide Mesh"],
        search: ["geometry nodes building generator", "geometry nodes procedural windows", "geometry nodes extrude individual faces"],
        hints: [
          "Make the walls from a cube whose side faces are cut into a grid (floors × windows). A Grid per facade is also fine.",
          "Select side faces with Normal Z ≈ 0. Extrude Mesh (Individual) with offset 0 first, so every face is its own island; Scale Elements on its Top output, then Extrude Mesh (Individual) with a negative offset: inset windows.",
          "Roof rim: top face → Scale Elements → Extrude up.",
        ],
        stretch: "Add a Menu Switch for the roof style: flat, sloped, or with an AC unit.",
      },
      {
        id: "cable-sag",
        title: "Hanging cables",
        goal:
          "Cables that hang between two Empties and sag in the middle. Move an Empty and the cable follows. Inputs: sag amount, number of cables, thickness.",
        learn: ["Shaping a curve with math", "Spline Parameter as 0 → 1", "Parabola: 4·t·(1−t)"],
        nodes: ["Object Info", "Curve Line", "Resample Curve", "Spline Parameter", "Math", "Set Position", "Curve to Mesh", "Curve Circle"],
        search: ["geometry nodes cable generator", "geometry nodes hanging wire", "geometry nodes sag curve"],
        hints: [
          "Curve Line Start/End = the two Object Info locations. Resample Curve to ~32 points.",
          "Offset Z = −sag × 4 × t × (1 − t), where t = Spline Parameter Factor.",
          "Several cables: Instance on Points / Duplicate Elements with a small random offset and a slightly different sag each.",
        ],
        stretch: "Power lines: a row of poles with cables between every pair of neighbours.",
      },
      {
        id: "road-curve",
        title: "Road along a curve",
        goal:
          "A flat road that follows a curve, with a dashed white center line and lamp posts every 10 m that switch sides.",
        learn: ["Profile curves", "Dashes: Curve to Points + short instances", "Alternating sides with Index"],
        nodes: ["Curve to Mesh", "Curve Line", "Curve to Points", "Instance on Points", "Index", "Math", "Translate Instances", "Join Geometry", "Set Material"],
        search: ["geometry nodes road along curve", "geometry nodes dashed line", "geometry nodes street lights curve"],
        hints: [
          "Road: Curve to Mesh with a horizontal Curve Line as the profile (from −w to +w).",
          "Dashes: Curve to Points every 2 m, instance a thin long box, use the Rotation output. Lift it a tiny bit to avoid z-fighting.",
          "Lamps: Curve to Points every 10 m (Length mode). Use a rotation around Z only (Math Arctan2 of Tangent Y and X, into Combine XYZ Z), or the lamps lie flat. side = (Index mod 2) × 2 − 1, then Translate Instances with Local Space on.",
        ],
        stretch: "Let the road follow a terrain with Raycast downward.",
      },
      {
        id: "greebles",
        title: "Sci-fi greebles",
        goal:
          "A flat panel covered with random raised blocks, inset panels and small boxes, like the hull of a spaceship.",
        learn: ["Random selections (Random Value Boolean)", "Chaining extrudes", "Top / Side outputs of Extrude Mesh"],
        nodes: ["Grid", "Subdivide Mesh", "Random Value", "Extrude Mesh", "Scale Elements", "Distribute Points on Faces", "Instance on Points"],
        search: ["geometry nodes greebles", "geometry nodes sci fi panels", "geometry nodes random extrude"],
        hints: [
          "Random Value (Boolean, probability 0.3) as the Selection of Extrude Mesh (Individual) with a random Offset Scale.",
          "Use the Top output of the first extrude as the selection for a second, inset extrude: Scale Elements on it first, then extrude down. Scaling after the extrude would taper the block.",
          "Scatter small cubes on the top faces for detail.",
        ],
        stretch: "Put it in a Repeat Zone so every iteration adds a smaller layer of detail.",
      },
      {
        id: "hex-tiles",
        title: "Hex tiles",
        goal:
          "A floor of hexagonal tiles with small gaps between them. Each tile has its own random height and shade.",
        learn: ["Offset lattices (odd rows shifted)", "Cylinder with 6 sides = hexagon", "Per-instance random values"],
        nodes: ["Grid", "Index", "Math", "Set Position", "Instance on Points", "Cylinder", "Random Value", "Store Named Attribute", "Dual Mesh"],
        search: ["geometry nodes hexagon grid", "geometry nodes hex tiles", "geometry nodes dual mesh"],
        hints: [
          "A hexagon is a Cylinder with Vertices = 6.",
          "Grid points: scale Y by √3/2 and shift every odd row by half a tile in X. A point's row is Index mod (Vertices Y), because a Grid counts along Y first.",
          "Random Value with ID gives each tile a stable random height. Store a random value for the shade.",
        ],
        stretch: "Dual Mesh on a subdivided Ico Sphere gives a ball of hexagons and 12 pentagons: a hex planet.",
      },
      {
        id: "tree-lowpoly",
        title: "Low-poly tree",
        goal:
          "A tapered trunk, branches that sprout along the upper half and point upward and outward, and lumpy leaf blobs at the branch tips.",
        learn: ["Curves on curves", "Endpoint Selection", "Noise displacement on blobs"],
        nodes: ["Curve Line", "Resample Curve", "Set Curve Radius", "Spline Parameter", "Curve to Points", "Instance on Points", "Realize Instances", "Endpoint Selection", "Ico Sphere", "Noise Texture", "Set Position", "Curve to Mesh"],
        search: ["geometry nodes tree generator", "geometry nodes low poly tree", "geometry nodes branches on curve"],
        hints: [
          "Trunk: Curve Line → Resample Curve → Curve to Mesh, with the taper from Spline Parameter (Factor) fed into the Scale input of Curve to Mesh (thick at the bottom).",
          "Branches: Curve to Points on the upper part, instance a short Curve Line, tilt it up and out. Realize Instances before you work on the branch curves.",
          "Leaves: on the realized branch curves, Delete Geometry (Point domain) with Selection = NOT Endpoint Selection (End Size 1), then Curve to Points → instance an Ico Sphere bumped by noise.",
        ],
        stretch: "Make it sway in the wind: offset by Noise Texture with Scene Time in W, more at the top.",
      },
      {
        id: "table-menu",
        title: "Furniture with a style menu",
        goal:
          "One parametric table. Inputs: width, depth, height, and a Leg Style dropdown with square, round or tapered legs. The legs always stay at the corners.",
        learn: ["Menu Switch and menu sockets", "Clean modifier UI (panels, defaults, min/max)", "Placing things on corners"],
        nodes: ["Menu Switch", "Group Input", "Cube", "Cylinder", "Cone", "Points", "Instance on Points", "Transform Geometry", "Join Geometry", "Combine XYZ"],
        search: ["geometry nodes menu switch", "geometry nodes parametric furniture", "geometry nodes modifier panel layout"],
        hints: [
          "Menu Switch starts with items A and B: rename them 'Square' and 'Round' and add 'Tapered'. Connect its Menu socket to Group Input to get a dropdown in the modifier.",
          "Four corner points: Points node with 4 points, positions from ±width/2, ±depth/2 (or the corners of a Grid with 2×2 vertices).",
          "In the N panel of the node editor, group the inputs into panels and set min/max values.",
        ],
        stretch: "Add a Linear Gizmo to drag the table height in the viewport (see Tier 6).",
      },
      {
        id: "per-face-buildings",
        title: "One building per face",
        goal:
          "A grid of city lots (faces of a mesh). Every lot gets its own building: inset from the lot edge, random height, some with a second, smaller tower on top.",
        learn: ["For Each Geometry Element zone", "Working on one face as its own geometry", "Stable randomness per element"],
        nodes: ["For Each Geometry Element Zone", "Extrude Mesh", "Scale Elements", "Random Value", "Index", "Face Area", "Join Geometry"],
        search: ["geometry nodes for each element zone", "geometry nodes city generator", "blender 4.3 for each zone"],
        hints: [
          "On the For Each Geometry Element Output node, set Domain to Face. The zone's Element output is then a mesh with just that one face.",
          "Inside: Scale Elements (inset) → Extrude Mesh up by a random height. Seed Random Value with the zone's Index.",
          "Use Face Area to make big lots taller.",
        ],
        stretch: "Swap in your Building generator group from earlier for each face.",
      },
    ],
  },
  {
    id: "t4",
    name: "Tier 4 · Loops & topology",
    blurb:
      "Use the Repeat zone for iteration and recursion, and the mesh's topology (which vertices connect to which) for graph algorithms. This is where fractals, mazes and lightning come from.",
    concepts: ["Repeat Zone", "Shortest Edge Paths", "Sample Nearest", "Index of Nearest", "Split to Instances"],
    exercises: [
      {
        id: "fractal-tree",
        title: "Fractal branching",
        goal:
          "A branching structure that starts as one trunk. Every iteration, each branch tip splits into 2-3 smaller branches at an angle. 6 iterations make a tree-like fractal.",
        learn: ["Repeat Zone with several state items", "Recursion as iteration", "Keeping track of 'tips' separately"],
        nodes: ["Repeat Zone", "Instance on Points", "Cylinder", "Rotate Rotation", "Rotate Vector", "Store Named Attribute", "Named Attribute", "Realize Instances", "Join Geometry", "Random Value"],
        search: ["geometry nodes repeat zone fractal", "geometry nodes recursive tree", "geometry nodes repeat zone tutorial"],
        hints: [
          "Repeat state: (1) all branches so far, (2) the current tips as points that store their Rotation and branch length as attributes.",
          "Each iteration: instance new short branches on the tips, rotated left/right of the parent direction, scaled by 0.7.",
          "The zone's default Geometry item can hold the tips; add a second Geometry item called Branches. Each iteration outputs the new tips and joins the new branches into Branches.",
        ],
        stretch: "Randomize the angles and lengths, and make it 3D (rotate around the parent axis too).",
      },
      {
        id: "menger",
        title: "Menger sponge",
        goal:
          "The classic fractal cube: split a cube into 3×3×3, remove the center and the middle of each face, and repeat on every remaining cube. Level 3.",
        learn: ["Repeat Zone with geometry that grows", "Selecting by a combination of conditions", "Instancing geometry onto itself"],
        nodes: ["Repeat Zone", "Cube", "Instance on Points", "Realize Instances", "Delete Geometry", "Compare", "Math", "Merge by Distance"],
        search: ["geometry nodes menger sponge", "geometry nodes fractal repeat zone", "geometry nodes 3x3x3 grid of points"],
        hints: [
          "You need the 20 sub-cube positions. Easiest: a Cube node with Vertices X/Y/Z = 3 gives the 26 outer points of a 3×3×3 grid. Delete the 6 face centres (2 coordinates are 0): 20 remain.",
          "Repeat: instance the current geometry on those 20 points, scale ×1/3, then Realize Instances.",
          "Merge by Distance at the end cleans up duplicate vertices.",
        ],
        stretch: "Make a Sierpinski pyramid with the same pattern: a tetrahedron and 4 corner points.",
      },
      {
        id: "lightning",
        title: "Lightning bolt",
        goal:
          "A jagged, glowing lightning bolt from the top of a grid to the bottom, with a few thinner side branches. A new seed gives a new bolt.",
        learn: ["Shortest Edge Paths (graph search on mesh edges)", "Edge Paths to Curves", "Random edge costs"],
        nodes: ["Grid", "Set Position", "Noise Texture", "Shortest Edge Paths", "Edge Paths to Curves", "Edge Vertices", "Random Value", "Index", "Compare", "Curve to Mesh"],
        search: ["geometry nodes shortest edge paths", "geometry nodes lightning", "geometry nodes edge paths to curves"],
        hints: [
          "Use an upright Grid (rotated 90° on X), jittered with noise. Grid indices run along Y first (index = x × Vertices Y + y). End Vertex = the bottom-middle vertex, picked with Index + Compare (Equal).",
          "Edge Cost = Random Value: the shortest path now wanders. Add extra cost to sideways edges so the bolt falls mostly downward: Edge Vertices gives both end positions, add about 0.9 when |dx| > |dz|.",
          "Edge Paths to Curves with Start Vertices = the top-middle vertex makes the main bolt. For branches, add Random Value (Boolean, probability about 0.004) for vertices in the upper part as extra start vertices: their paths join the main bolt.",
        ],
        stretch: "Change the seed every frame (Scene Time Frame as Seed) for a flickering bolt.",
      },
      {
        id: "maze",
        title: "Maze generator",
        goal:
          "A perfect maze: every cell can be reached from every other cell, and there is exactly one route between any two. The corridors are raised paths on a grid.",
        learn: ["A shortest-path tree is a spanning tree", "Shortest Edge Paths' Next Vertex Index", "Turning a graph into geometry"],
        nodes: ["Grid", "Shortest Edge Paths", "Random Value", "Edge Paths to Curves", "Curve to Mesh", "Quadrilateral", "Index", "Compare"],
        search: ["geometry nodes maze generator", "geometry nodes shortest edge paths maze", "spanning tree maze"],
        hints: [
          "Random Edge Cost + one End Vertex (pick it by Index; Grid indices run along Y first). Every vertex now has a single 'next vertex' towards the end. Those links form a tree.",
          "Edge Paths to Curves with all vertices as Start Vertices draws every vertex's route to the end. Together they are the whole tree = maze corridors.",
          "Sweep the curves with a Quadrilateral profile (width about 0.4 × the cell size). Set the size on the profile itself. Merge by Distance cleans up where the tubes overlap.",
        ],
        stretch: "Build the walls instead of the corridors: walls are the edges of the 'dual' grid that the tree does not cross.",
      },
      {
        id: "relax-points",
        title: "Point relaxation",
        goal:
          "Start with random points that clump. Each iteration pushes every point away from its nearest neighbour, until the points are spread evenly. Left: before. Right: after.",
        learn: ["Index of Nearest", "Iterative solvers in a Repeat Zone", "Sampling another element's value"],
        nodes: ["Repeat Zone", "Distribute Points on Faces", "Index of Nearest", "Sample Index", "Evaluate at Index", "Position", "Vector Math", "Set Position"],
        search: ["geometry nodes index of nearest", "geometry nodes relax points", "lloyd relaxation geometry nodes"],
        hints: [
          "To get clumps to start with, squash random points toward the centre: Position × length(Position) ÷ half-size. Then: Index of Nearest gives each point the index of its closest neighbour, and Evaluate at Index with Position gives where that neighbour is.",
          "Direction away = normalize(Position − neighbour). Push only when the neighbour is closer than a radius R: step = max(0, R − distance) × 0.35, applied with Set Position.",
          "Repeat 20-50 times. Clamp the points so they stay inside the square.",
        ],
        stretch: "Keep the points on a curved surface with Sample Nearest Surface after each step.",
      },
      {
        id: "voronoi-cells",
        title: "Cracked ground",
        goal:
          "Dry, cracked earth: the ground is split into irregular cells with dark gaps between them. Each cell is raised and tilted a little.",
        learn: ["Sample Nearest to assign each face to a cell", "Split to Instances by group", "Instances as editable chunks"],
        nodes: ["Grid", "Distribute Points on Faces", "Sample Nearest", "Split to Instances", "Sample Index", "Scale Instances", "Rotate Instances", "Translate Instances", "Random Value", "Extrude Mesh"],
        search: ["geometry nodes voronoi fracture", "geometry nodes split to instances", "geometry nodes cracked ground"],
        hints: [
          "Scatter ~60 'cell center' points. For each face of a fine grid, Sample Nearest gives the closest center: that is the face's cell ID.",
          "Split to Instances (Face domain, Group ID = cell ID): each cell is now one instance.",
          "The instances keep their world position, so scale and rotate them around their own cell centre: Scale Instances to 0.9 with Center = Sample Index of the centre points at the Group ID, and Rotate Instances with the same Pivot Point. Randomly lift them, realize, and Extrude Mesh (positive offset) for thickness.",
        ],
        stretch: "Animate an earthquake: offset the cells with noise over time.",
      },
    ],
  },
  {
    id: "t5",
    name: "Tier 5 · Simulation",
    blurb:
      "The Simulation zone remembers its result from the previous frame, so you can build physics, growth and cellular automata yourself. Values made inside the zone can only leave it through the Simulation Output node. Tip: use the Bake button on the Simulation Output node (or a Bake node) to freeze heavy results.",
    concepts: ["Simulation Zone", "Delta Time", "Velocity as an attribute", "Spawning & killing points", "Bake"],
    exercises: [
      {
        id: "bounce-points",
        title: "Bouncing balls (literally)",
        anim: true,
        goal:
          "This is the bouncing ball exercise, in Geometry Nodes. Balls drop from random heights, fall with gravity, bounce on the floor and lose energy with each bounce until they come to rest.",
        learn: ["Simulation Zone state", "Velocity as a stored attribute", "Integrating: v += g·dt, p += v·dt", "Collisions with a simple condition"],
        nodes: ["Simulation Zone", "Points", "Random Value", "Store Named Attribute", "Named Attribute", "Vector Math", "Separate XYZ", "Compare", "Switch", "Set Position", "Instance on Points"],
        search: ["geometry nodes simulation zone tutorial", "geometry nodes bouncing particles", "geometry nodes gravity simulation"],
        hints: [
          "Before the zone: create points at random heights and store 'velocity' = (0,0,0).",
          "Inside: velocity += (0,0,−9.81) × Delta Time. position += velocity × Delta Time.",
          "If Z < radius: set Z to radius and velocity Z to −velocity Z × 0.7 (Compare + Switch).",
        ],
        stretch: "Bounce on any mesh: Raycast along the velocity and reflect it with the Hit Normal.",
      },
      {
        id: "emitter",
        title: "Particle fountain",
        anim: true,
        goal:
          "A fountain: new particles spawn every frame from a small disc, shoot up with a random spread, arc down, and shrink and disappear after 2 seconds.",
        learn: ["Spawning new points inside a simulation", "Unique seed per frame", "Age and lifetime", "Deleting dead particles"],
        nodes: ["Simulation Zone", "Distribute Points on Faces", "Mesh Circle", "Scene Time", "Join Geometry", "Store Named Attribute", "Named Attribute", "Delete Geometry", "Random Value", "Instance on Points"],
        search: ["geometry nodes particle system simulation zone", "geometry nodes emitter", "geometry nodes particle lifetime"],
        hints: [
          "Inside the zone: distribute a few new points on the emitter, with Seed = Scene Time Frame, so every frame gets new points.",
          "Give the new points 'age' = 0 and a random upward 'velocity', then Join them with the existing ones.",
          "Every frame: age += Delta Time. Delete Geometry where age > lifetime. Scale instances by 1 − age ÷ lifetime.",
        ],
        stretch: "Color by speed. Add a ground plane they bounce on (reuse Bouncing balls).",
      },
      {
        id: "trails",
        title: "Motion trails",
        anim: true,
        goal:
          "A few glowing points wander around in curvy paths. Each leaves a ribbon trail that thins out and fades behind it.",
        learn: ["Keeping a history in a simulation", "Points to Curves with Curve Group ID", "Ordering points with Weight"],
        nodes: ["Simulation Zone", "Points", "ID", "Noise Texture", "Set Position", "Join Geometry", "Store Named Attribute", "Delete Geometry", "Points to Curves", "Curve to Mesh", "Set Curve Radius"],
        search: ["geometry nodes trails", "geometry nodes points to curves", "geometry nodes particle trails simulation"],
        hints: [
          "Two state geometries: 'heads' (the moving points, in the zone's main Geometry item) and 'history' (old positions). Add the second Geometry item with the + on the Simulation Output.",
          "Every frame, copy the heads into the history with 'age' = 0 and 'trail' = the head's ID. Increase age by 1 for all history points and delete those that are too old.",
          "Points to Curves: Curve Group ID = trail, Weight = −age (orders the points along the curve). Set Curve Radius to 1 − age ÷ max age for the taper, and plug a Radius node into Curve to Mesh's Scale input so the taper shows.",
        ],
        stretch: "Make the heads follow a moving Empty with a little noise.",
      },
      {
        id: "snow",
        title: "Snow buildup",
        anim: true,
        goal:
          "Snowflakes fall onto an object and stick where they land. Over time a white layer builds up, only on the upward-facing parts.",
        learn: ["Collisions with Raycast", "Freezing particles by a flag", "Separate Geometry to split moving and settled points"],
        nodes: ["Simulation Zone", "Distribute Points on Faces", "Raycast", "Object Info", "Store Named Attribute", "Separate Geometry", "Join Geometry", "Set Position", "Points to SDF Grid", "Grid to Mesh"],
        search: ["geometry nodes snow accumulation", "geometry nodes raycast collision", "geometry nodes sticky particles"],
        hints: [
          "Spawn flakes at a high plane every frame, falling at a fixed speed with a little sideways noise.",
          "Raycast straight down from each flake over a distance of one step. If it hits, move it to the Hit Position and set 'stuck' = true.",
          "Separate Geometry by 'stuck': settled flakes are no longer moved. Instance a small sphere on every flake, or turn the settled points into one mesh with Points to SDF Grid → Grid to Mesh.",
        ],
        stretch: "Only stick where Hit Normal Z > 0.5. Flakes that hit steep slopes slide off.",
      },
      {
        id: "game-of-life",
        title: "Game of Life",
        anim: true,
        goal:
          "Conway's Game of Life on a 64×64 grid. Live cells are raised cubes. Gliders and blinkers move across the board.",
        learn: ["Neighbourhood lookup with index math", "Discrete (step-based) simulation", "Boolean state attributes"],
        nodes: ["Simulation Zone", "Grid", "Index", "Evaluate at Index", "Math", "Compare", "Boolean Math", "Store Named Attribute", "Instance on Points"],
        search: ["geometry nodes game of life", "geometry nodes cellular automata", "geometry nodes evaluate at index neighbors"],
        hints: [
          "Start with a random 'alive' boolean (Random Value, probability 0.3).",
          "The 8 neighbours of index i are i±1, i±columns, i±columns±1. Use 8 Evaluate at Index nodes and add them up. To wrap at the edges, turn the index into x and y (Math Floor and Floored Modulo), add the offset, wrap with Floored Modulo, and turn it back into an index.",
          "Rule: alive next = (n = 3) or (alive and n = 2). Instance cubes only where alive.",
        ],
        stretch: "Color by how long a cell has been alive.",
      },
      {
        id: "infection",
        title: "Spreading infection",
        anim: true,
        goal:
          "A red stain starts at one point on a sphere and spreads over the surface. It grows faster in some areas than others, and the infected surface bulges outward.",
        learn: ["Blur Attribute as diffusion", "Simulating on an existing mesh", "Noise-driven speed"],
        nodes: ["Simulation Zone", "Blur Attribute", "Store Named Attribute", "Named Attribute", "Math", "Noise Texture", "Object Info", "Geometry Proximity", "Set Position", "Normal"],
        search: ["geometry nodes blur attribute", "geometry nodes infection spread", "geometry nodes growth simulation"],
        hints: [
          "Start: 'infected' = 1 near an Empty, 0 everywhere else.",
          "Every frame: Blur Attribute of 'infected' (1 iteration). New = min(1, blurred × gain), with a noise-driven gain between about 0.95 and 1.3. Keep max(old, new). A gain much above 1.5 floods the whole sphere in a few frames.",
          "Displace along Normal by infected × bulge. Color by the same value.",
        ],
        stretch: "Two infections of different colors that compete for the surface.",
      },
      {
        id: "boids",
        title: "Swarm",
        anim: true,
        goal:
          "200 arrow-shaped agents swarm after a moving target. They turn smoothly, keep a little distance from each other and point where they fly.",
        learn: ["Steering forces", "Index of Nearest for separation", "Aligning instances to velocity"],
        nodes: ["Simulation Zone", "Object Info", "Index of Nearest", "Evaluate at Index", "Vector Math", "Store Named Attribute", "Set Position", "Instance on Points", "Cone", "Align Rotation to Vector"],
        search: ["geometry nodes boids", "geometry nodes swarm simulation", "geometry nodes flocking"],
        hints: [
          "Seek: desired = normalize(target − position) × max speed. velocity += (desired − velocity) × turn rate.",
          "Separation: push away from the nearest neighbour when it is closer than a radius.",
          "Clamp the speed, then instance cones aligned to the velocity.",
        ],
        stretch: "Add alignment and cohesion with Geometry Proximity / Sample Nearest to more neighbours.",
      },
    ],
  },
  {
    id: "t6",
    name: "Tier 6 · Interaction, tools & data",
    blurb:
      "Geometry Nodes can do more than modifiers. They can make viewport gizmos and edit-mode tools, react to the camera, read images, CSV files and sound, and draw text.",
    concepts: ["Gizmos", "Node tools", "Strings & numbers", "Import nodes", "Camera & sound"],
    exercises: [
      {
        id: "gizmo-arch",
        title: "Arch with gizmos",
        goal:
          "A stone arch whose width and height you change by dragging arrows in the viewport. A dial sets how many stones it has. No need to touch the modifier panel.",
        learn: ["Linear Gizmo / Dial Gizmo", "Gizmos attach to group inputs", "Building an arc from a half circle"],
        nodes: ["Linear Gizmo", "Dial Gizmo", "Group Input", "Curve Circle", "Arc", "Curve to Points", "Instance on Points", "Cube", "Realize Instances"],
        search: ["geometry nodes gizmos", "blender linear gizmo geometry nodes", "geometry nodes arch"],
        hints: [
          "Arc node (half circle) → Curve to Points → instance wedge-shaped boxes along it. Two pillars under the ends. If the stones twist, build the rotation yourself from the point position (atan2) instead of using the Rotation output.",
          "Plug a Linear Gizmo into the Width input socket of Group Input. An arrow appears in the viewport when the object is active.",
          "Set the gizmo's Position to where the arrow should be, for example the top of the arch.",
        ],
        stretch: "Add a Transform Gizmo to place a keystone decoration.",
      },
      {
        id: "node-tool",
        title: "Your own Edit Mode tool",
        goal:
          "A menu operator 'Scatter Pebbles on Selection'. In Edit Mode, select faces, run the tool, and real geometry (pebbles) is added only on those faces. You can undo it like any other tool.",
        learn: ["Node tools (group type: Tool)", "Selection input in tools", "Where tool operators appear in menus"],
        nodes: ["Selection", "Distribute Points on Faces", "Instance on Points", "Ico Sphere", "Realize Instances", "Join Geometry", "Set Selection", "3D Cursor"],
        search: ["geometry nodes node tools", "blender node tools tutorial", "geometry nodes tool selection"],
        hints: [
          "In the node editor header, switch the editor type from Modifier to Tool and press New.",
          "Mark the group as Edit Mode and Mesh in the Tool settings. It shows up in the 3D viewport header menus.",
          "Selection gives the selected faces. Distribute on them, realize, and Join with the original mesh.",
        ],
        stretch: "A second tool: 'Snap selection to 3D Cursor height' with the 3D Cursor node.",
      },
      {
        id: "dimensions",
        title: "Live dimension labels",
        goal:
          "Measurement lines with arrows next to an object, showing its width, depth and height as text ('2.40 m'). Scale the object and the numbers update.",
        learn: ["Bounding Box", "Numbers to strings (Value to String, Join Strings)", "Text as geometry"],
        nodes: ["Object Info", "Bounding Box", "Vector Math", "Separate XYZ", "Value to String", "Join Strings", "String to Curves", "Fill Curve", "Curve Line", "Curve to Mesh", "Transform Geometry"],
        search: ["geometry nodes measure dimensions", "geometry nodes value to string", "geometry nodes text from number"],
        hints: [
          "Bounding Box gives Min and Max. Size = Max − Min.",
          "Value to String (2 decimals) → Join Strings with ' m' → String to Curves → Fill Curve. If the text comes out as 'm 2.40', swap the order of the two links into Join Strings.",
          "Line: Curve Line from Min to the Min + (size X, 0, 0) corner, offset a little outward. Place the label at the midpoint.",
        ],
        stretch: "Show the area of the top face and the volume of the box as well.",
      },
      {
        id: "pixel-art",
        title: "Image to voxels",
        goal:
          "Load a small pixel-art image and turn every pixel into a colored cube. Transparent pixels are skipped. Brighter pixels stick out further.",
        learn: ["Image Texture in Geometry Nodes", "Image Info for size", "Using color as data"],
        nodes: ["Grid", "Image Texture", "Image Info", "Position", "Map Range", "Instance on Points", "Cube", "Delete Geometry", "Store Named Attribute", "Separate Color"],
        search: ["geometry nodes image texture", "geometry nodes pixel art voxels", "geometry nodes image to mesh"],
        hints: [
          "A Grid with one vertex per pixel (use Image Info Width/Height).",
          "Convert Position to 0..1 coordinates (Map Range) and use them as the Image Texture Vector. Set the interpolation to Closest.",
          "Delete Geometry where Alpha < 0.5. Store the color as an attribute for the material.",
        ],
        stretch: "Animate the cubes flying in one by one, ordered by brightness.",
        note: "Sample image: assets/slime.png in the repo.",
      },
      {
        id: "csv-chart",
        title: "3D bar chart from CSV",
        goal:
          "Import a CSV file of monthly temperatures and get a 3D bar chart: one bar per month, height = temperature, colored cold → warm, with a label under each bar.",
        learn: ["Import CSV", "Columns become attributes", "Labels from data"],
        nodes: ["Import CSV", "Named Attribute", "Index", "Combine XYZ", "Set Position", "Instance on Points", "Cube", "Value to String", "String to Curves", "Store Named Attribute"],
        search: ["geometry nodes import csv", "geometry nodes data visualization", "geometry nodes bar chart"],
        hints: [
          "Import CSV gives a point cloud. Each column becomes a named attribute, so look in the Spreadsheet for its name.",
          "X = Index × spacing. Instance unit cubes, Scale Z = temperature (move the cube's origin to its bottom first).",
          "Labels: String to Curves on each point (or a Format String with the month number).",
        ],
        stretch: "Make the bars grow from 0 to full height when the animation starts.",
        note: "Sample data: assets/temperatures.csv in the repo.",
      },
      {
        id: "audio-bars",
        title: "Audio visualizer",
        anim: true,
        goal:
          "A ring of 48 bars that jump to music: bass on one side, treble on the other. The bars are smoothed so they do not flicker.",
        learn: ["Sample Sound Frequencies (new in 5.2)", "Sound sockets", "Mapping index to frequency bands"],
        nodes: ["Sample Sound Frequencies", "Group Input", "Mesh Circle", "Index", "Math", "Scene Time", "Instance on Points", "Cube", "Align Rotation to Vector", "Simulation Zone"],
        search: ["blender sample sound frequencies", "geometry nodes audio visualizer", "blender 5.2 geometry nodes sound"],
        hints: [
          "Add a Sound input to the group (on Group Input, a new socket of type Sound) and pick the sound file in the modifier panel.",
          "Each bar gets a band: Low = f(index), High = f(index + 1). Bands are best spaced exponentially (bass needs narrow bands).",
          "Time = Scene Time Seconds. Bar scale Z = sqrt(amplitude) × gain. Give higher bands more gain (for example × (1 + 4 × index ÷ 48)), because treble is much quieter than bass.",
        ],
        stretch: "Smooth with a Simulation Zone: new = mix(old, amplitude, 0.3).",
        note: "Sample sound: assets/chords.wav in the repo.",
      },
      {
        id: "camera-cull",
        title: "Camera culling",
        goal:
          "A huge forest scatter, but only trees the camera can see are kept, and far-away ones are sparser. In the top view you see a wedge (the camera's view) filled with trees.",
        learn: ["Active Camera + Object Info", "Matrices: world → camera space", "Optimizing scatters"],
        nodes: ["Active Camera", "Object Info", "Camera Info", "Invert Matrix", "Transform Point", "Separate XYZ", "Math", "Compare", "Delete Geometry", "Random Value"],
        search: ["geometry nodes camera culling", "geometry nodes frustum culling", "geometry nodes active camera"],
        hints: [
          "Object Info of the Active Camera (or of any camera object) gives its Transform matrix. Invert Matrix → Transform Point turns each point into camera space.",
          "In camera space the camera looks down −Z. A point is visible when |x| < −z × tan(fov ÷ 2), and the same for y. For a camera, tan(fov ÷ 2) = (sensor width ÷ 2) ÷ focal length.",
          "Distance thinning: delete if Random Value > some falloff of −z.",
        ],
        stretch: "Keep a small margin outside the view so shadows from hidden trees stay.",
      },
    ],
  },
  {
    id: "t7",
    name: "Tier 7 · Advanced data & new systems",
    blurb:
      "Newer systems from Blender 4.x and 5.x: closures (pass behaviour around), bundles (pass many values over one wire), lists, volume/SDF grids and the XPBD physics solver.",
    concepts: ["Closures", "Bundles", "Lists", "SDF grids", "XPBD"],
    exercises: [
      {
        id: "closures",
        title: "Swappable behaviour (closures)",
        goal:
          "One Scatter node group that takes a closure input for how each instance is rotated. The same scatter, three behaviours: random tilt, look at a target, and follow the surface normal.",
        learn: ["Closure zone", "Evaluate Closure", "Closure signatures (input/output names must match)"],
        nodes: ["Closure", "Evaluate Closure", "Group Input", "Distribute Points on Faces", "Instance on Points", "Align Rotation to Vector", "Random Value"],
        search: ["blender closures geometry nodes", "blender 5.0 closures bundles", "geometry nodes evaluate closure"],
        hints: [
          "Inside the Scatter group: Evaluate Closure with inputs 'Position', 'Normal' and output 'Rotation'.",
          "Outside: a Closure zone with the same input/output names (add them with + on the Closure Output and on Evaluate Closure). Inside the zone, build the rotation however you like.",
          "Make three closures and switch between them with a Menu Switch on the closure wire.",
        ],
        stretch: "A closure for 'scale' too. Combine both closures in a bundle (next exercise).",
      },
      {
        id: "bundles",
        title: "Style presets (bundles)",
        goal:
          "Three variants of a procedural mushroom (or anything else) that differ only by a 'style' bundle: cap color, cap size, stem height, spots on/off. All of that goes through one wire into nested groups.",
        learn: ["Combine Bundle / Separate Bundle", "Passing many values through one socket", "Switching whole presets"],
        nodes: ["Combine Bundle", "Separate Bundle", "Get Bundle Item", "Join Bundle", "Menu Switch", "Group Input"],
        search: ["geometry nodes bundles", "blender 5.0 bundles tutorial", "geometry nodes combine bundle"],
        hints: [
          "Combine Bundle with items 'cap_color', 'cap_size', 'stem_height', 'spots'.",
          "Give the mushroom group one Bundle input. Inside, Separate Bundle with the same item names.",
          "Make three Combine Bundles (presets) and a Menu Switch to pick one.",
        ],
        stretch: "Use Join Bundle to override one value of a preset.",
      },
      {
        id: "lists",
        title: "Skyline from a list",
        goal:
          "A list of numbers becomes a city skyline: one tower per number, sorted from short to tall, with towers below a threshold filtered out.",
        learn: ["Lists (Combine List, Field to List)", "Sort List / Filter List", "Get List Item"],
        nodes: ["Combine List", "Field to List", "Sort List", "Filter List", "Get List Item", "List Length", "Mesh Line", "Instance on Points", "Index"],
        search: ["geometry nodes lists", "blender 5.2 lists geometry nodes", "geometry nodes sort list"],
        hints: [
          "Field to List with Count = 30 and a Random Value field gives a list of 30 numbers.",
          "Sort List orders them: to sort by the values themselves, plug Get List Item (the list, at Index) into Sort Weight. Filter List with a Compare on the same value as Selection removes the short ones.",
          "Mesh Line with Count = List Length; each point reads its height with Get List Item (Index = point index).",
        ],
        stretch: "Read the numbers from a text file with Import Text and Split String.",
      },
      {
        id: "sdf-blobs",
        title: "SDF blobs",
        anim: true,
        goal:
          "Blobs that orbit each other and merge smoothly where they touch, like metaballs or lava-lamp wax, built with SDF volume grids.",
        learn: ["Signed distance fields", "Points to SDF Grid", "SDF Grid Boolean / Fillet / Offset", "Grid to Mesh"],
        nodes: ["Points", "Points to SDF Grid", "Mesh to SDF Grid", "SDF Grid Boolean", "SDF Grid Fillet", "SDF Grid Offset", "Grid to Mesh", "Scene Time", "Set Position"],
        search: ["geometry nodes sdf grid", "blender sdf volume geometry nodes", "geometry nodes metaballs"],
        hints: [
          "Animate a few points (sin/cos of time), each with a radius attribute.",
          "Points to SDF Grid makes one SDF. The blob radii must overlap to merge; SDF Grid Fillet (about 20 iterations) rounds the crease where they meet.",
          "Grid to Mesh turns it back into a mesh; add Set Shade Smooth. A smaller Voxel Size gives more detail but is slower.",
        ],
        stretch: "Cut a moving hole with SDF Grid Boolean (Difference) and a Mesh to SDF Grid of a cube.",
      },
      {
        id: "xpbd-cloth",
        title: "Cloth flag (XPBD)",
        anim: true,
        goal:
          "A flag pinned along one edge that falls, then waves in the wind, simulated in Geometry Nodes with the XPBD solver.",
        learn: ["XPBD Solver (5.2, experimental)", "Using the bundled physics node assets", "Pinning"],
        nodes: ["Cloth Dynamics (Experimental)", "Custom Force", "Combine Bundle", "Grid", "Triangulate", "Noise Texture", "Scene Time", "XPBD Solver"],
        search: ["blender 5.2 xpbd cloth", "blender geometry nodes cloth simulation", "blender 5.2 hair dynamics geometry nodes"],
        hints: [
          "Do not start from the raw XPBD Solver node. Use the node asset 'Cloth Dynamics (Experimental)' from the Add menu: it already contains the solver, pinning, gravity and damping, and needs no Simulation zone. Set Stretchiness to about 1 (0 lets the cloth crumple).",
          "Lay a Grid flat in the XY plane (about 29×43 vertices) and Triangulate it, or the quads shear and collapse. Pin the vertices with the lowest X through the Pin Group input. Gravity makes it fall and hang from that edge.",
          "Wind: add the Custom Force asset (Mode = Field, Force = a Noise Texture vector moving with Scene Time). Put its Force Bundle into a Combine Bundle item and plug that bundle into the Effectors input of Cloth Dynamics.",
        ],
        stretch: "Tear it: look at the 'Tearing Effector' asset.",
      },
    ],
  },
  {
    id: "t8",
    name: "Tier 8 · Boss projects",
    blurb:
      "Big projects that combine everything above. Plan them like small productions: break each one into node groups, test each part on its own, then connect them.",
    concepts: ["Node group architecture", "Combining systems", "Performance"],
    exercises: [
      {
        id: "city",
        title: "Procedural city block",
        goal:
          "Roads from curves, lots from what is left between the roads, a unique building on every lot, street lamps along the roads and some cars scattered on them.",
        learn: ["Combining curve, mesh and instance workflows", "Group design: one group per job", "Keeping it fast (instances until the end)"],
        nodes: ["Curve to Mesh", "Mesh Boolean", "For Each Geometry Element Zone", "Curve to Points", "Instance on Points", "Menu Switch", "Realize Instances"],
        search: ["geometry nodes city generator", "geometry nodes procedural city tutorial", "geometry nodes buildings on faces"],
        hints: [
          "Re-use: Road along a curve + One building per face + Building generator.",
          "Lots: a big plane minus the road meshes (Mesh Boolean difference), then use the faces or islands as lots. Simpler start: a Grid of points spaced (building + road width) apart, one building per point.",
          "Keep everything as instances until the very end.",
        ],
        stretch: "Taller buildings near the center (distance to an Empty).",
      },
      {
        id: "ivy",
        title: "Crawling ivy",
        anim: true,
        goal:
          "Ivy that grows over any mesh: stems crawl over the surface, branch now and then, and get leaves.",
        learn: ["Simulation with curves", "Sticking to surfaces (Sample Nearest Surface / Geometry Proximity)", "Branching in a simulation"],
        nodes: ["Simulation Zone", "Geometry Proximity", "Sample Nearest Surface", "Raycast", "Points to Curves", "Curve to Mesh", "Instance on Points", "Random Value"],
        search: ["geometry nodes ivy generator", "geometry nodes crawling growth", "geometry nodes grow on surface"],
        hints: [
          "Keep 'tips' as points with a direction. Each frame, move the tips forward a little, then snap them back to the surface with Geometry Proximity (target: Faces). Sample Nearest Surface (Value = Normal) gives the surface normal: flatten the direction onto it.",
          "Store every visited position with a stem ID (like Motion trails). Points to Curves gives the stems.",
          "With a small random chance, duplicate a tip with a new ID and a rotated direction: that is a branch.",
        ],
        stretch: "Make the ivy prefer to grow upward and avoid the underside of objects.",
      },
      {
        id: "forest-growth",
        title: "Growing forest",
        anim: true,
        goal:
          "A clearing becomes a forest. Trees grow, drop seeds that sprout nearby, and seedlings that are too close to a big tree die. Over time the trees spread out naturally.",
        learn: ["Population simulation", "Rules based on neighbours", "Driving a tree generator by age"],
        nodes: ["Simulation Zone", "Index of Nearest", "Evaluate at Index", "Store Named Attribute", "Delete Geometry", "Join Geometry", "Random Value", "Instance on Points"],
        search: ["geometry nodes ecosystem simulation", "geometry nodes forest growth", "procedural forest simulation"],
        hints: [
          "Each tree is a point with 'age' and 'size'. Size grows with age up to a maximum.",
          "Mature trees spawn seed points at a random offset with a low probability per frame.",
          "Kill a tree if its nearest neighbour is bigger and closer than (sizes added together) × factor.",
        ],
        stretch: "Instance your Low-poly tree, scaled and varied by age.",
      },
      {
        id: "differential-growth",
        title: "Differential growth",
        anim: true,
        goal:
          "A small circle of points grows into a wrinkly, brain-coral-like shape: it subdivides where it stretches, pushes away from itself and never self-intersects.",
        learn: ["Curve resampling in a simulation", "Repulsion between neighbours", "Keeping simulations stable"],
        nodes: ["Simulation Zone", "Curve Circle", "Resample Curve", "Subdivide Curve", "Index of Nearest", "Geometry Proximity", "Evaluate at Index", "Set Position", "Curve to Mesh"],
        search: ["geometry nodes differential growth", "differential growth blender", "geometry nodes coral growth"],
        hints: [
          "Each frame: pull each point toward the average of its 2 curve neighbours (smoothing) and push it away from nearby points (repulsion).",
          "Then Resample Curve by length, so long segments get new points. Shrink that length slowly over time (for example 0.13 → 0.05), or the circle only inflates and never wrinkles.",
          "Use small steps: large steps make it explode. Keep the repulsion radius close to the resample length, or the point count runs away and eats your RAM.",
        ],
        stretch: "Do it on a surface (3D) instead of a flat plane.",
        note: "The picture shows an early stage. Real coral-like shapes need many more frames and a few thousand points.",
      },
      {
        id: "planet",
        title: "Tiny planet",
        goal:
          "A small stylized planet: noise continents and an ocean, mountains with snowy peaks, trees only on gentle green land, and a few clouds floating around.",
        learn: ["Working on a sphere (normals instead of Z)", "Masks from height and slope", "Layering many systems"],
        nodes: ["Ico Sphere", "Noise Texture", "Set Position", "Normal", "Position", "Vector Math", "Distribute Points on Faces", "Instance on Points", "Align Rotation to Vector", "Store Named Attribute"],
        search: ["geometry nodes planet", "geometry nodes procedural planet", "geometry nodes tiny planet"],
        hints: [
          "Displace along the Normal by noise. 'Height' = length(Position) − radius.",
          "Ocean: a second sphere at the sea level radius.",
          "Trees: Distribute where height > sea level and the slope is gentle (dot of Normal and normalize(Position)). Align them to the normal.",
        ],
        stretch: "Hex mode: Dual Mesh on the sphere for a board-game planet.",
      },
    ],
  },
  {
    id: "t9",
    name: "Tier 9 · Boss projects ++",
    blurb:
      "Known algorithms from graphics and simulation research, rebuilt in Geometry Nodes. Someone has built each one in Geometry Nodes before (see 'See it done'), but no step-by-step tutorial exists. You study the algorithm itself and translate it into nodes. Plan days, not hours, for each one.",
    concepts: ["Translating algorithms into nodes", "Grids as data", "Solvers & iterations", "Performance", "Debugging with the Viewer"],
    exercises: [
      {
        id: "reaction-diffusion",
        title: "Reaction-diffusion coral",
        anim: true,
        goal:
          "A surface covered in organic Turing patterns (spots, stripes or maze-like coral) that grow out of noise over time. The pattern is then pushed outward, so it becomes real relief.",
        learn: ["The Gray-Scott model", "A Laplacian with Blur Attribute", "Two attributes as simulation state", "Several solver steps per frame"],
        nodes: ["Simulation Zone", "Repeat Zone", "Blur Attribute", "Store Named Attribute", "Named Attribute", "Math", "Random Value", "Set Position", "Normal"],
        search: ["gray scott reaction diffusion explained", "blender geometry nodes reaction diffusion", "karl sims reaction diffusion"],
        hints: [
          "Two attributes per vertex: A (starts at 1 everywhere) and B (starts at 0; set to 1 where Random Value (Boolean, probability 0.03) is true).",
          "Laplacian ≈ Blur Attribute(value, 1 iteration) − value. Blur is already a strong average, so scale the diffusion down: dA ≈ 0.45 and dB ≈ 0.22 (keep the 2:1 ratio).",
          "Each step: A += dA·∇²A − A·B² + f·(1 − A) and B += dB·∇²B + A·B² − (k + f)·B, with f ≈ 0.055, k ≈ 0.062. Compute both new values from the OLD A and B (store them in temporary attributes, then copy them back). Run about 24 steps per frame with a Repeat Zone inside the Simulation Zone.",
          "Relief: Set Position with an offset of B × height along Z (or along the Normal on a curved surface). Other f and k pairs give spots, stripes or mazes; Karl Sims' page has a map of them.",
        ],
        stretch: "Use the pattern as a mask: extrude only where B is high, or turn its isolines into curves.",
        refs: [
          ["Karl Sims: Reaction-Diffusion Tutorial", "https://www.karlsims.com/rd.html"],
          ["Higgsas: GN Reaction Diffusion Solver", "https://higgsas.gumroad.com/l/rds"],
        ],
      },
      {
        id: "physarum",
        title: "Slime mold network",
        anim: true,
        goal:
          "Thousands of agents crawl over a plane, leave a trail and follow each other's trails. From that simple rule a glowing, vein-like transport network forms, like the slime mold Physarum polycephalum.",
        learn: ["Agent-based simulation", "A grid as a 'trail map' that points read and write", "Diffusion and decay", "Sensors at angles"],
        nodes: ["Simulation Zone", "Repeat Zone", "Grid", "Points", "Sample Nearest", "Sample Index", "Geometry Proximity", "Blur Attribute", "Vector Math", "Random Value", "Store Named Attribute", "Set Position"],
        search: ["physarum simulation explained", "sage jenson physarum", "slime mold simulation agents trail map"],
        hints: [
          "Two state geometries: the agents (points with a heading angle) and a trail map (a Grid with a 'trail' attribute). Add the second Geometry item with the + on the Simulation Output (and on the Repeat zone, if you run several steps per frame).",
          "Each step, every agent senses the trail at three spots about 0.4 units ahead, at −0.6, 0 and +0.6 rad (Sample Nearest on the grid, then Sample Index of 'trail'). Unless the centre is the strongest, turn by clamp((L − R) × 1.5, −1, 1) × 0.5 rad, add a random jitter of ±0.5 rad, and move forward. Without these numbers the agents collapse into a few thick lines.",
          "Deposit: each grid vertex measures the distance to the nearest agent (Geometry Proximity, target Points) and adds (1 − distance ÷ cell size, clamped to 0..1) × 0.25 to its trail. Then diffuse with Blur Attribute and decay by multiplying by about 0.9.",
          "Wrap the agents around at the edges (Vector Math Wrap) so the network fills the whole square. 12 000 agents on a 130 × 130 grid with 3 steps per frame already look good.",
        ],
        stretch: "Run it on a sphere or any mesh instead of a flat grid, or let the agents avoid an obstacle mask.",
        refs: [
          ["Sage Jenson: Physarum", "https://cargocollective.com/sagejenson/physarum"],
          ["Blender Artists: Physarum Dystopia (Geometry Nodes)", "https://blenderartists.org/t/physarum-dystopia/1653704"],
        ],
      },
      {
        id: "erosion",
        title: "Hydraulic erosion",
        goal:
          "A noise terrain that looks real. Thousands of raindrops run downhill, pick up sediment on steep parts and drop it where they slow down. Sharp gullies and smooth deposit fans form, like on real mountains.",
        learn: ["Particles moving on a heightfield", "Gradients from neighbouring heights", "Writing per-droplet changes back to the terrain", "Why this is slow, and how to speed it up"],
        nodes: ["Repeat Zone", "Grid", "Noise Texture", "Sample Nearest", "Sample Index", "Geometry Proximity", "Index", "Vector Math", "Blur Attribute", "Store Named Attribute", "Set Position"],
        search: ["hydraulic erosion algorithm explained", "sebastian lague hydraulic erosion", "blender geometry nodes erosion simulation"],
        hints: [
          "Keep the terrain height in a named attribute while it runs (vertex Z stays 0; Set Position at the very end). Start many droplets at random positions, each carrying velocity, water and sediment. Give each a life of about 30 steps and then respawn it: blend with a 0/1 'fresh' value instead of a Switch.",
          "Each step the droplet goes downhill: the direction is the terrain gradient under it (compare neighbour heights, or use the XY of the surface Normal). It speeds up, moves and loses a bit of water.",
          "Capacity = max(height drop this step, 0.03) × speed × water × 0.6. Change = (sediment − capacity) × 0.2, clamped between −0.006 (erode) and +0.003 (deposit). Without the clamps the deposits pile up into spikes.",
          "Writing back is the hard part. Store each droplet's change on the droplet; each terrain vertex reads the change of its nearest droplet (Sample Nearest → Sample Index), weighted by a brush 1 − distance ÷ (1.7 × cell size) from Geometry Proximity. Blur that change (3 iterations) before adding it to the height. Two state geometries (droplets and terrain) in one Repeat Zone of a few hundred steps work for a still.",
        ],
        stretch: "Add thermal erosion: material slides down wherever the slope is steeper than the angle of repose.",
        refs: [
          ["Job Talle: Simulating hydraulic erosion", "https://jobtalle.com/simulating_hydraulic_erosion.html"],
          ["Sebastian Lague: Hydraulic Erosion", "https://sebastian.itch.io/hydraulic-erosion"],
          ["Blender Artists: GN landscape with erosion simulation", "https://blenderartists.org/t/geometry-node-landscape-with-erosion-simulation/1537953"],
        ],
      },
      {
        id: "particle-fluid",
        title: "Particle fluid (dam break)",
        anim: true,
        goal:
          "A block of water particles in a glass box collapses and sloshes. It splashes up the far wall and settles, and the particles neither clump nor fly apart. A thin 2D slice is fine.",
        learn: ["Position-based dynamics (predict, correct, update)", "Density from a grid instead of a neighbour list", "Substeps and stability", "Meshing particles"],
        nodes: ["Simulation Zone", "Repeat Zone", "Points", "Rasterize Points", "Grid Gradient", "Sample Grid", "Index of Nearest", "Store Named Attribute", "Set Position", "Points to SDF Grid", "Grid to Mesh"],
        search: ["position based fluids explained", "ten minute physics fluid simulation", "blender geometry nodes fluid simulation"],
        hints: [
          "PBD loop: save the old position, add gravity to the velocity and move, fix the positions with constraints, then velocity = (new − old) ÷ dt.",
          "Index of Nearest gives only one neighbour, which is not enough for density. Splat the particles into a density grid with Rasterize Points (add a Density item) and read it back at each particle (Sample Grid). Pressure = max(density − rest density, 0). Splat that pressure into a second grid, take its Grid Gradient, and move each particle against it, from high toward low pressure. (Pushing down the plain density gradient fails: inside an evenly over-dense clump that gradient is zero.)",
          "Repeat the push a few times per step (Repeat Zone) and cap each move, or the particles explode. Clamp the particles inside the box after every push, remove the velocity into the walls, and cap the speed, because velocity = move ÷ dt turns small pushes into large velocities.",
          "Picture: Points to SDF Grid (radius about 1.2 × the particle spacing) → Grid to Mesh (Threshold 0) turns the particles into a water surface.",
        ],
        stretch: "Go 3D, add an obstacle the water flows around, and color the particles by speed (white foam).",
        refs: [
          ["Ten Minute Physics (Matthias Müller)", "https://matthias-research.github.io/pages/tenMinutePhysics/index.html"],
          ["BlenderNation: 2D Fluid Simulation in Geometry Nodes", "https://www.blendernation.com/2023/02/24/2d-fluid-simulation-in-geometry-nodes/"],
        ],
      },
      {
        id: "rigid-spheres",
        title: "Ball pit (rigid collisions)",
        anim: true,
        goal:
          "Hundreds of spheres of different sizes pour into a bowl. They collide, roll and pile up, without passing through each other or through the bowl.",
        learn: ["Collision detection and response", "Constraint solving in a Repeat Zone (XPBD style)", "Mesh colliders with Geometry Proximity", "Stability: substeps, damping, friction"],
        nodes: ["Simulation Zone", "Repeat Zone", "Index of Nearest", "Evaluate at Index", "Geometry Proximity", "Store Named Attribute", "Vector Math", "Set Position", "Instance on Points"],
        search: ["position based dynamics collisions", "xpbd rigid body explained", "blender geometry nodes collision simulation"],
        hints: [
          "Each sphere is a point with a radius and a velocity. Predict the positions with gravity, solve the collisions, then get the velocity from how far each point moved.",
          "Sphere against sphere: Index of Nearest gives the closest neighbour, and Evaluate at Index reads its position and radius. If they overlap, push both apart by half the overlap. Repeat many times per frame so whole piles settle.",
          "Sphere against bowl: Geometry Proximity to the bowl mesh (Sample Position = the sphere's position). If the distance is less than the radius, push the sphere out along (position − closest point). An open hemisphere shell works as the bowl. Run several substeps per frame (a Repeat Zone inside the Simulation Zone).",
          "Friction: on contact, damp the part of the velocity that runs along the surface.",
        ],
        stretch: "Boxes instead of spheres: build each box from a few spheres and hold them together with distance constraints.",
        refs: [
          ["Blender devtalk: rigid body physics in Geometry Nodes", "https://devtalk.blender.org/t/experiment-rigid-body-physics-in-geometry-nodes/35428"],
          ["Ten Minute Physics (Matthias Müller)", "https://matthias-research.github.io/pages/tenMinutePhysics/index.html"],
        ],
      },
      {
        id: "fracture",
        title: "Voronoi fracture",
        anim: true,
        goal:
          "An object shatters into convex chunks (Voronoi cells), which fall and tumble apart. The new inner faces get a different material, so the cuts read clearly.",
        learn: ["Voronoi cells", "Per-cell cutting with For Each and booleans, or with SDF grids", "Tagging new faces for an inner material", "Simple per-chunk motion"],
        nodes: ["Mesh to Volume", "Distribute Points in Volume", "For Each Geometry Element Zone", "Geometry Proximity", "Volume Cube", "Get Named Grid", "Grid to Mesh", "Mesh Boolean", "Set Material", "Rotate Instances"],
        search: ["voronoi fracture algorithm", "blender geometry nodes voronoi fracture", "blender geometry nodes mesh fracturing"],
        hints: [
          "Scatter cell centres inside the object: Mesh to Volume (raise Interior Band Width so the volume is filled, not hollow) → Distribute Points in Volume. Density 5 on a 2.4 m cube gives about 13 cells.",
          "A Voronoi cell is all the space that is closer to its centre than to any other centre. Per centre (For Each zone): start with the object and cut away the half-space beyond the bisector plane to each nearby centre.",
          "SDF alternative (used for the picture): fill a Volume Cube with Density = max(object SDF, distance to this centre − distance to the nearest OTHER centre). That is negative only inside this centre's cell. Get Named Grid ('density') → Grid to Mesh (Threshold 0). The nearest other centre: Geometry Proximity on the centres with this one deleted.",
          "Faces that did not exist on the original object are the cut faces: give them a stone or wood interior material.",
        ],
        stretch: "Start the break at an impact point: chunks near it fly first and fastest.",
        refs: [
          ["blender.org demo files: 'Mesh Fracturing' by Simon Thommes", "https://www.blender.org/download/demo-files/"],
          ["Higgsas toolset manual (SDF and fracture nodes)", "https://higgsas-geo-nodes-manual.readthedocs.io/en/latest/"],
        ],
      },
      {
        id: "space-colonization",
        title: "Space colonization tree",
        goal:
          "A tree that grows into a crown shape you choose. Its branches compete for space, fill the volume in a natural way and get thicker toward the trunk.",
        learn: ["The space colonization algorithm (Runions et al. 2007)", "Attraction points, influence radius and kill distance", "Growing a node network in a Repeat Zone", "Branch thickness from the number of descendants"],
        nodes: ["Repeat Zone", "Mesh to Volume", "Distribute Points in Volume", "Sample Nearest", "Sample Index", "Field Average", "Geometry Proximity", "Delete Geometry", "Join Geometry", "Points to Curves", "Set Curve Radius", "Curve to Mesh"],
        search: ["space colonization algorithm trees", "runions space colonization", "procedural tree growth algorithm"],
        hints: [
          "Attraction points fill the crown: Mesh to Volume of an egg-shaped mesh (voxel size about 0.12), then Distribute Points in Volume. The tree starts as a short trunk of a few nodes.",
          "Each iteration, Sample Nearest gives every attraction point its nearest node. Store that index as a 'group' attribute (−1 if beyond the influence radius) and the direction to the point as a vector. Give the tree nodes group = their own Index and direction 0. Join both point sets and use Field Average (Value = direction, Group ID = group): every node now holds the average pull. Delete the attraction points again, drop nodes with almost no pull, and move the rest by normalize(average) × step: those are the new nodes.",
          "Delete attraction points that are closer than the kill distance to any node (Geometry Proximity → Delete Geometry).",
          "Store each node's parent index. Draw each branch as a 2-point curve: duplicate every node into a point at the node and one at its parent (Sample Index at the parent index), with Curve Group ID = node index, then Points to Curves → Curve to Mesh (a Radius node into its Scale). Easy thickness: from the node's age (the iteration it was born in). Hard version: the pipe model (r³ = sum of the children's r³).",
        ],
        stretch: "Grow several trees from one point cloud, so they compete for the same space.",
        refs: [
          ["Space Colonization Tree Generator (Blender extension, Python)", "https://extensions.blender.org/add-ons/space-colonization-tree-generator/"],
        ],
      },
      {
        id: "wfc",
        title: "Wave Function Collapse",
        goal:
          "A tile map (roads, rivers and grass, or a 3D building kit) where every tile fits its neighbours perfectly, generated from adjacency rules. Every seed gives a new valid layout.",
        learn: ["Constraint solving", "'Still possible tiles' as a bit mask", "Entropy, collapse and propagation", "Long-running Repeat Zones"],
        nodes: ["Repeat Zone", "Grid", "Bit Math", "Integer Math", "Field Min & Max", "Evaluate at Index", "Random Value", "Index Switch", "Instance on Points", "Store Named Attribute"],
        search: ["wave function collapse explained", "wave function collapse algorithm tiles", "blender wave function collapse"],
        hints: [
          "Every cell stores a bit mask of the tiles that are still possible (all bits set at the start). Entropy = the number of set bits.",
          "Each iteration: find the undecided cell with the lowest entropy (Field Min & Max, plus a little noise to break ties). Pick one of its possible tiles at random and clear the other bits.",
          "Propagate: each cell ANDs its mask with what its 4 neighbours still allow (Evaluate at Index on the neighbours + a lookup of allowed tiles per side). Repeat the propagation a few times after each collapse.",
          "Easier first version (the one in the picture): store each cell's road edges as bits (E=1, N=2, W=4, S=8) and fill one cell per Repeat iteration (Index = Iteration). A cell's W bit must equal its left neighbour's E bit, and its S bit its lower neighbour's N bit (Grid index = x × N + y, so left = index − N and below = index − 1). Free edges get random bits, and the border gets 0. Then upgrade it to real WFC.",
        ],
        stretch: "Go 3D with a modular building kit, or add tile weights so grass is more common than crossroads.",
        refs: [
          ["Maxim Gumin: WaveFunctionCollapse (the original)", "https://github.com/mxgmn/WaveFunctionCollapse"],
          ["WFC 3D Generator (Blender extension)", "https://extensions.blender.org/add-ons/wfc-3d-generator/"],
        ],
      },
      {
        id: "path-tracer",
        title: "Ray tracer in Geometry Nodes",
        goal:
          "Render an image without a render engine. A grid of 'pixels' shoots rays into the scene with Raycast and gets shading, shadows and a mirror sphere. It stores the colors on itself, so the pixel grid is the picture.",
        learn: ["Camera rays from a pixel grid", "Raycast for hits, shadows and reflections", "Bounces in a Repeat Zone", "Progressive sampling in a Simulation Zone"],
        nodes: ["Grid", "Object Info", "Active Camera", "Raycast", "Vector Math", "Repeat Zone", "Simulation Zone", "Random Value", "Store Named Attribute", "Instance on Points"],
        search: ["ray tracing in one weekend", "how ray tracing works", "blender geometry nodes raycast"],
        hints: [
          "Pixels: a Grid with one vertex per pixel. Use each point's XY as image coordinates: ray direction = normalize(forward + right × x × k + up × y × k). Keep the ray state (position, direction, throughput, accumulated color) as named attributes on the pixel points.",
          "Raycast against the scene geometry (Join Geometry of the objects). Its Attribute input reads one attribute of the hit surface (for example a stored 'col'), so set its data type to match; use one more Raycast per extra attribute. Lambert shading = max(0, Hit Normal · light direction). A second Raycast from the hit point toward the light gives the shadow.",
          "Reflections: in a Repeat Zone, update the ray attributes at each hit: reflect the direction (Vector Math Reflect) and multiply the throughput by the surface color. 3 bounces are plenty. Show the result as instanced quads colored by the stored color.",
          "Soft shadows and anti-aliasing: jitter the rays with Random Value and average the frames in a Simulation Zone.",
        ],
        stretch: "Add refraction (a glass sphere) and depth of field.",
        refs: [
          ["Blender Artists: Creating a Ray Tracer in Geometry Nodes", "https://blenderartists.org/t/creating-a-ray-tracer-in-geometry-nodes/1568870"],
          ["Ray Tracing in One Weekend (book series)", "https://raytracing.github.io/"],
        ],
      },
      {
        id: "snake-game",
        title: "Playable Snake",
        anim: true,
        goal:
          "Snake that you play in the viewport while the timeline runs. Steer by moving an Empty, eat food, grow, and the game restarts when you bite yourself. The score floats above the board.",
        learn: ["Game state in a Simulation Zone", "Discrete time steps", "Input from objects", "Collision checks and resets"],
        nodes: ["Simulation Zone", "Object Info", "Grid", "Points", "Index", "Evaluate at Index", "Compare", "Switch", "Random Value", "Instance on Points", "Value to String", "String to Curves"],
        search: ["blender geometry nodes snake game", "blender simulation nodes game", "snake game logic explained"],
        hints: [
          "State: the snake as points (head = index 0), a direction, the food position and a score.",
          "Move one cell every N frames: each segment takes the position of the segment in front of it (Evaluate at Index with Index − 1), and the head moves one cell in the current direction. Read the head and tail with Sample Index (Index 0 and Domain Size − 1).",
          "Input: compare the Empty's location with the head (Object Info) and pick the direction along the axis with the larger distance. If that would be a 180° reversal, turn 90° toward the target's other axis instead.",
          "Food: when the head reaches the food, join one extra point at the old tail position and move the food to a random free cell. Watch the Join Geometry order, so the new point does not become index 0 (the head). Any segment on the head's cell → reset.",
        ],
        stretch: "Two players, or a Pong game with two paddles.",
        refs: [
          ["Snake Game (Playable), Geometry Nodes (free .blend)", "https://samilmansur.gumroad.com/l/snake-game-geonodes"],
          ["BlenderNation: Interactive Games With Geometry Nodes Simulation", "https://www.blendernation.com/2022/12/16/interactive-games-with-geometry-nodes-simulation/"],
          ["Blender Artists: Snake game (geo nodes)", "https://blenderartists.org/t/snake-game-geo-nodes/1655885"],
        ],
      },
    ],
  },
];

// What Geometry Nodes can do, as a map of the whole field, with a pointer to the tiers that cover each part.
const CAPABILITIES = [
  ["Scatter & instance", "Put copies of objects on points, faces, curves. Forests, rocks, crowds, debris.", "T1, T2"],
  ["Procedural modeling", "Generate meshes from parameters: buildings, furniture, cables, roads, kitbash.", "T3"],
  ["Curves & hair", "Create, trim, resample and sweep curves. Vines, cables, hair, trails, text.", "T1-T3, T5"],
  ["Motion graphics", "Animate with time and math: waves, reveal effects, typography, loops.", "T1, T2"],
  ["Attributes & shading", "Calculate data per point/face and hand it to materials: masks, wear, gradients.", "T0, T2"],
  ["Loops & fractals", "Repeat a step N times: fractals, recursive growth, relaxation solvers.", "T4"],
  ["Graph & topology", "Use mesh connectivity: shortest paths, islands, neighbours, mazes, lightning.", "T4"],
  ["Simulation", "Keep state between frames: particles, physics, growth, cellular automata, cloth (XPBD).", "T5, T7"],
  ["Volumes & SDF", "Signed distance fields and volume grids: blobs, smooth booleans, remeshing.", "T7"],
  ["Tools & gizmos", "Build your own edit-mode operators and viewport handles.", "T6"],
  ["Data & I/O", "Read CSV, OBJ, PLY, STL, text, images and sound. Make text and labels.", "T6"],
  ["Advanced data flow", "Closures, bundles and lists, for clean, reusable node systems.", "T7"],
  ["Algorithms from research", "Reaction-diffusion, erosion, slime molds, WFC, fluids, ray tracing: known algorithms rebuilt in nodes.", "T9"],
];
