# SVG Animator for Krita

[![Engine tests](https://github.com/SmithWillSuffice/svg-animator/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/SmithWillSuffice/svg-animator/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/Python-3.10-blue?logo=python&logoColor=white)
![Krita](https://img.shields.io/badge/Krita-5.0.8_tested-blue?logo=krita)
[![License](https://img.shields.io/badge/License-GPL--3.0--or--later-purple)](LICENSE)
[![Release](https://img.shields.io/github/v/release/SmithWillSuffice/svg-animator)](https://github.com/SmithWillSuffice/svg-animator/releases)


**Minimalist cartoon animation with Inkscape, Krita and a little JSON.**

SVG Animator is a small Python extension for Krita. 

The idea is to work with local software, without using LLM slop, and 
keep your little cartoon animations your own imaginative craft work.
Like xkcd for anime.

The Krita plugin allwos you to simple characters, props and diagrams in 
Inkscape, describe their motion with keyframes in a JSON file, and let 
the plugin generate separately editable animation layers in Krita. It is 
intended for short stick-figure comics, educational illustrations and 
mathematical or scientific animations. But LOW ENEGRY usage.

![Three actual rendered frames: opening shot, ball experiment and upside-down reveal](docs/images/testing_gravity_storyboard.png)

*Testing Gravity*, the included eight-second example. The images above 
are rendered from the supplied SVG artwork and animation specification.

**Note:** I left you some homework in this example. The persons feet 
should have magnetic shoes, and you should line up the magnet with 
their shoe. You can open the project in Krita and make the adjustments, 
or edit the Inkscape SVG source and JSON, your choice.

## Contents

- [Features and workflow](#features-and-workflow)
- [Requirements](#requirements)
- [Installation](#installation)
- [Quick smoke test](#quick-smoke-test)
- [Tutorial: Testing Gravity](#tutorial-testing-gravity)
- [JSON animation reference](#json-animation-reference)
- [Working with the master SVG](#working-with-the-master-svg)
- [Troubleshooting](#troubleshooting)
- [Development and releases](#development-and-releases)
- [Limitations](#limitations)
- [License](#license)

## Features and workflow

- A single layered Inkscape SVG can be the master artwork for an entire animation.
- JSON defines the layer stacking order, timing, translation, rotation, scale, opacity and pivot points.
- A global camera transform can pan, rotate and zoom the scene while leaving captions and backgrounds fixed.
- Five interpolation modes generate intermediate frames: linear, ease-in, ease-out, smooth and hold.
- Original multi-file SVG projects and hybrid projects remain supported.
- The plugin invokes Inkscape's command-line renderer automatically, caches identical transformations, imports the PNG sequences into Krita, and cleans up its temporary files.
- Complete the animation with hand-drawn effects, extra layers and Krita's own timeline tools, then render to an image sequence or video.

The interactive graphics applications are just Inkscape and Krita. Editing the JSON requires a text editor; there is no separate Python command to run for each animation, no package server, and no additional graphical animation editor.

```mermaid
flowchart TD
    A["Inkscape: master SVG"]
    B["Text editor: choreography (JSON)"]
    C["Krita plugin: extract layers and interpolate"]
    D["Inkscape CLI: rasterize temporary PNGs"]
    E["Krita: animated paint layers"]
    F["Save .kra; touch up and render"]
    A --> C
    B --> C
    C --> D --> E --> F
```

The source artwork remains vector-based. Generated animation layers in Krita are raster paint layers, not native transform-mask curves. To change the automated motion, edit and re-import the JSON.

## Requirements

| Component | Purpose |
|---|---|
| Krita with Python scripting enabled | Hosts the plugin; Krita 5.0.8 on Linux Mint has been successfully used |
| Python 3 and PyQt5 supplied by Krita | Embedded scripting environment; the reported working system uses Python 3.10.12 |
| Inkscape 1.x | SVG editing and command-line rendering; executable must be named `inkscape` and visible on the plugin's PATH |
| Text editor | Edit the animation JSON |
| FFmpeg (optional) | Export MP4 or animated GIF from Krita 5.0.8 |
| Git (optional) | Obtain or contribute to the repository |

There are **no third-party pip dependencies for the plugin**. The `requirements.txt` file is intentionally empty apart from comments. Do not try to install the Krita Python API with pip; it is provided by Krita.

On Linux Mint or Debian-based GNU/Linux, the repository packages are typically installed with:

```bash
sudo apt update
sudo apt install krita inkscape ffmpeg
```

If you already have working installations, do not reinstall them. Verify the command-line renderer using:

```bash
inkscape --version
command -v inkscape
command -v ffmpeg
```

Krita must expose its Python Plugin Manager. Native distribution packages are the simplest configuration; Flatpak or other sandboxed builds may have a different resource directory and may not be able to invoke the system Inkscape executable. Windows and macOS have not been tested.

## Installation

### Install manually (recommended on Linux Mint)

Obtain this repository as a ZIP or clone it, then open a terminal in 
the directory containing `svg_animator.desktop` and `svg_animator/`.

Close Krita. Copy the plugin registration file and package to 
Krita's Python plugins directory:

```bash
mkdir -p ~/.local/share/krita/pykrita
cp svg_animator.desktop ~/.local/share/krita/pykrita/
cp -r svg_animator ~/.local/share/krita/pykrita/
```

The relevant tree must look exactly like this:

```text
~/.local/share/krita/pykrita/
├── svg_animator.desktop
└── svg_animator/
    ├── __init__.py
    ├── engine.py
    └── plugin.py
```

**Do not unpack the repository into a second directory called `svg_animator` inside `pykrita`.** The registration file and Python package must be siblings, and the package name must match the `X-KDE-Library` value in the registration file.

If your Krita uses a different resource directory, open **Settings → Manage Resources → Open Resource Folder** and use its `pykrita/` subdirectory instead.

1. Start Krita.
2. Open **Settings → Configure Krita → Python Plugin Manager**.
3. Enable **SVG Animator** and confirm.
4. Completely close and restart Krita.
5. Open **Tools → Scripts → Import SVG Animation Project**.

Your artwork and JSON files do not belong in `pykrita/`; keep them in any convenient project directory.

### Install from a plugin release ZIP

An installation ZIP can be built with the included packaging utility (see [Development and releases](#development-and-releases)). In supported Krita builds, choose **Tools → Scripts → Import Python Plugin…**, select that ZIP, restart Krita, enable SVG Animator in the Python Plugin Manager, and restart again. A GitHub source-code ZIP is not the same thing as this installation ZIP: it normally has an outer directory.

For updates, close Krita before replacing the installed Python files. Keep your source projects and previously edited `.kra` files separately.

See the [official Krita plugin installation documentation](https://docs.krita.org/en/user_manual/python_scripting/install_custom_python_plugin.html).

## Quick smoke test

The examples directory contains `test.json`, a white background and a black ball. It is a useful first check because it exercises both Inkscape rendering and Krita's animation import with very few frames.

1. Click **Tools → Scripts → Import SVG Animation Project**.
2. Open [examples/test.json](examples/test.json).
3. Wait for the import to finish.
4. Select Krita's Animation workspace, or enable **Settings → Dockers → Animation Timeline**.
5. Press Play.

Expected result: a 640 × 360 canvas, 12 frames per second, frames 0–12, two layers, and a ball travelling at constant velocity from (160, 180) to (480, 180). At frame 6 the centre is (320, 180). Save the new document as `test.kra` if desired.

The last frame is 12, so there are 13 frames in the project; the interval between the first and last frame is one second. Playback including the final frame lasts approximately 1.083 seconds.

## Tutorial: Testing Gravity

### 1. Open the master artwork

Open [examples/Testing_Gravity_master.svg](examples/Testing_Gravity_master.svg) in Inkscape. Open the Layers and Objects panel with Ctrl+Shift+L.

The cartoon features an experimental physicist who releases a ball. It appears to accelerate upwards and hit the ceiling. A camera zoom-out and half-turn reveal the physicist hanging upside down inside a box beneath a large magnet. Gravity still works.

The master SVG contains seven independently editable layers. In the JSON they appear in this order, **bottom to top**:

| Layer | Artwork | Coordinate space |
|---|---|---|
| `white` | White background | Screen |
| `room` | Rectangular box | World |
| `magnet` | Horseshoe magnet attached outside the box | World |
| `person` | Stick figure | World |
| `ball` | Black ball | World |
| `intro` | Opening caption | Screen |
| `outro` | Closing caption | Screen |

You can change the artwork in place. Keep the original layer names unless you also update the JSON. The closing caption starts hidden in the editor, so it does not collide with the opening caption while designing. The plugin makes the selected layer visible for rendering and lets its animated opacity control when it appears.

### 2. Understand the choreography

Open [examples/testing_gravity_master.json](examples/testing_gravity_master.json) in a text editor. The project is 640 × 360, at 12 fps, with 96 frames (0–95, eight seconds of playback). The full working specification below is also in the example file.

```json
{
  "name": "Testing Gravity",
  "source": "Testing_Gravity_master.svg",
  "width": 640,
  "height": 360,
  "fps": 12,
  "frames": 96,
  "camera": {
    "pivot": [320, 180],
    "keys": [
      {"frame": 0, "scale": 1.65},
      {"frame": 43, "scale": 1.65},
      {"frame": 72, "scale": 0.78, "angle": 180, "ease": "smooth"}
    ]
  },
  "layers": [
    {"name": "white", "world": false},
    {"name": "room"},
    {"name": "magnet"},
    {"name": "person"},
    {
      "name": "ball",
      "keys": [
        {"frame": 0},
        {"frame": 23},
        {"frame": 35, "y": -157, "ease": "ease_in"},
        {"frame": 37, "y": -147},
        {"frame": 40, "y": -157},
        {"frame": 43, "y": -157}
      ]
    },
    {
      "name": "intro",
      "world": false,
      "keys": [
        {"frame": 0},
        {"frame": 23},
        {"frame": 24, "opacity": 0, "ease": "hold"}
      ]
    },
    {
      "name": "outro",
      "world": false,
      "keys": [
        {"frame": 0, "opacity": 0},
        {"frame": 73, "opacity": 1, "ease": "hold"}
      ]
    }
  ]
}
```

| Frame | Time (s) | Event |
|---:|---:|---|
| 0 | 0.00 | Establish the apparently ordinary laboratory |
| 23 | 1.92 | Ball's final rest keyframe |
| 24 | 2.00 | Opening caption disappears; ball starts moving |
| 35 | 2.92 | Ball reaches the apparent ceiling |
| 37 | 3.08 | Ball rebounds slightly |
| 40 | 3.33 | Ball returns to the ceiling |
| 43 | 3.58 | Last close-up keyframe |
| 72 | 6.00 | Camera has rotated 180° and zoomed out |
| 73 | 6.08 | Closing caption appears |
| 95 | 7.92 | Final still frame |

### 3. Accelerate the ball

In the initial design, the ball centre is at (295, 220). At frame 35 it has moved by -157 pixels in the vertical direction to (295, 63). SVG's vertical coordinate increases downwards, so a negative displacement moves an object up.

The `ease_in` interpolation from frame 23 to 35 uses a quadratic in time. If the ball moves from displacement 0 to -157 in one second, then at half a second it has moved only -39.25 pixels. This is the constant-acceleration-from-rest case for one-dimensional motion. The short rebound is deliberately cartoon physics rather than a simulation.

To keep an object stationary, repeat its current state in a later keyframe before starting the next movement. The following two keyframes inherit the previous displacement:

```json
{"frame": 40, "y": -157},
{"frame": 43}
```

### 4. Zoom out and rotate

The camera pivots about the page centre (320, 180). The opening scale is 1.65: the room is cropped and the magnet is out of view. From frame 43 to frame 72 its world-space transform smoothly changes to scale 0.78 and rotation 180 degrees, revealing the upside-down room.

The close crop is deliberately strong in this small demo; the impact against the apparent ceiling may be outside the visible close-up. If you want a visible impact, adjust the opening camera scale and/or translation in both initial camera keyframes, or prepare a separate wider shot. For example a vertical camera offset changes which part of the room is visible. Check that the magnet remains concealed until the reveal.

The background and text layers specify `"world": false` so they remain fixed on screen while the room rotates.

### 5. Import and play

Save your SVG and JSON in the same folder, then select **Tools → Scripts → Import SVG Animation Project** and open `testing_gravity_master.json`.

The plugin extracts each named layer, generates its sequence of transparent images, and creates a new Krita document. It may take several minutes, depending on your machine and artwork. Use the Animation Timeline to scrub the frames and press Play. The expected playback range is 0–95 at 12 fps.

Save the new document as `Testing_Gravity.kra`. The original multi-file example, `testing_gravity.json`, is also included for comparison; it uses separate `.svg` assets but has the same choreography.

### 6. Add some hand-drawn touches

In Krita, create a separate paint layer called `Impact`. In the Animation Timeline, select an appropriate frame, right-click and create a blank keyframe. Draw a few little impact marks if the ceiling is visible, or add an expression or a sound-effect caption. Create another blank keyframe when you want the marks to disappear. You can also add separate dialogue or expression layers to the resulting document.

Always keep these additions on separate layers and save your work. Re-importing the JSON creates a **new** document; it does not update generated layers in place or carry over hand-drawn changes. If you need to change the automated trajectory, preserve the old `.kra` and manually transfer the touch-ups to the new project if appropriate.

### 7. Render the animation

In Krita 5.0.8 choose **File → Render Animation**. Use frames 0–95, 12 fps, and choose MP4/H.264 or an image sequence. If Krita requests an FFmpeg executable, use the path reported by `command -v ffmpeg` (usually `/usr/bin/ffmpeg`). Export at 640 × 360 for this demo.

For more information, see the [Krita animation manual](https://docs.krita.org/en/user_manual/animation.html) and [Render Animation reference](https://docs.krita.org/en/reference_manual/render_animation.html).

## JSON animation reference

JSON uses double-quoted property names and strings, lowercase `true` and `false`, and no trailing commas or comments. The examples below show the complete supported v0.2 animation vocabulary; properties outside this vocabulary are not implemented. The engine does not enforce a formal JSON Schema and may silently ignore unrecognised fields, so pay particular attention to spelling.

### Project-level fields

| Field | Type | Required / default | Meaning |
|---|---|---|---|
| `name` | string | optional; filename stem | New Krita document name |
| `source` | string | required for master-only layers | Path to the layered master SVG |
| `width` | positive integer | required | Canvas width in pixels |
| `height` | positive integer | required | Canvas height in pixels |
| `fps` | positive integer | required | Frames per second |
| `frames` | positive integer | required | Number of frames, indexed 0 through `frames - 1` |
| `camera` | object | optional | Shared camera transformation |
| `layers` | nonempty array of objects | required | Layers in bottom-to-top stacking order |

Paths are relative to the folder containing the JSON, not the current working directory; absolute paths also work. An example directory can be moved as a unit without changing any relative paths.

At frame number $n$ the sample time is $t=n/\mathrm{fps}$. The last displayed sample time is $(N-1)/\mathrm{fps}$ and a sequence of $N$ frames has playback duration $N/\mathrm{fps}$. For instance, two seconds at 24 fps means 48 frames numbered 0–47.

### Layer fields

| Field | Type | Required / default | Meaning |
|---|---|---|---|
| `name` | string | required | Krita layer name; also the exact top-level Inkscape layer label for a master source |
| `svg` | string | optional with master; otherwise required | Standalone SVG asset path; overrides the master source for this layer |
| `world` | boolean | `true` | Whether this layer receives the camera transform |
| `pivot` | array of two numbers | `[0, 0]` | Rotation and scaling centre in original SVG coordinates |
| `keys` | array of keyframe objects | `[]` | Object keyframes; empty means identity transform and full animated opacity |

Keep named animation layers unique and use valid numeric pivots. Only layers listed in the JSON are rendered; arbitrary top-level drawing objects outside the selected Inkscape layer are not carried over.

Three source modes are supported:

- **Master:** set top-level `source`; omit layer-level `svg`.
- **Individual:** omit `source`; specify `svg` on every layer.
- **Hybrid:** set `source` and use a layer-level `svg` override where needed.

### Keyframe fields

The same interpolation mechanism serves object and camera keys.

| Field | Type | Default | Meaning |
|---|---|---|---|
| `frame` | integer | required | Keyframe index; valid range 0 to `frames - 1` |
| `x` | finite number | 0 | Horizontal translation in SVG units; positive right |
| `y` | finite number | 0 | Vertical translation in SVG units; positive down |
| `angle` | finite number | 0 | Rotation in degrees about the pivot; positive clockwise in SVG's downward-y coordinates |
| `scale` | finite positive number | 1 | Uniform scaling about the pivot |
| `opacity` | number in [0, 1] | 1 | Animated layer opacity, multiplied by existing SVG opacity |
| `ease` | string | `"linear"` | Interpolation into this keyframe from its predecessor |

All these numbers are absolute offsets or factors relative to the original artwork, not increments. A rotation of 360° can produce a complete revolution when interpolated from 0°; the engine interpolates signed numeric angles directly and does not choose the shortest route.

Scale must be strictly positive. Use opacity 0 to disappear. Negative scale, separate x/y scaling, shear, perspective, morphing, path or node interpolation and rigging are not implemented.

Keyframes must be sorted by strictly increasing frame number, with no duplicates. Omitted transform values inherit the most recently specified state; an omitted `ease` always means linear for that segment. Before the first keyframe the object has the first keyframe's state, and after the last keyframe it holds the last state. When no keyframes exist, the defaults apply. Thus an object needing a transition from its initial state should explicitly have a frame-0 keyframe.

Example: move 200 pixels right, then turn 90° at a shoulder pivot.

```json
{
  "name": "arm",
  "pivot": [240, 230],
  "keys": [
    {"frame": 0},
    {"frame": 24, "x": 200},
    {"frame": 48, "angle": 90, "ease": "smooth"}
  ]
}
```

The final x translation is 200, since the rotation keyframe inherits it. Setting `"x": 0` at frame 48 instead would return the arm to its original horizontal position while rotating.

### Interpolation

For successive keyframes at $n_0$ and $n_1$, define normalized time

$$
u=\frac{n-n_0}{n_1-n_0}.
$$

Every animated numeric property $q$ is independently interpolated as

$$
q(n)=q_0+(q_1-q_0)f(u).
$$

| Easing | Function | Use |
|---|---|---|
| `linear` | $u$ | Constant rate of change |
| `ease_in` | $u^2$ | Starts at rest and accelerates |
| `ease_out` | $1-(1-u)^2$ | Decelerates towards rest |
| `smooth` | $3u^2-2u^3$ | Smooth start and stop |
| `hold` | 0 for $u<1$; 1 at $u=1$ | Instant switch at the destination frame |

The `ease` field is on the **destination** keyframe, and applies to all properties that change over that interval. Separate objects into different animation layers if you need independent easing per property or object. The first keyframe's easing has no preceding interval.

For a fade, use `opacity` with linear or smooth interpolation:

```json
"keys": [
  {"frame": 0, "opacity": 0},
  {"frame": 12, "opacity": 1, "ease": "linear"},
  {"frame": 36},
  {"frame": 48, "opacity": 0, "ease": "smooth"}
]
```

For cut-on/cut-off text, use `hold`:

```json
"keys": [
  {"frame": 0, "opacity": 0},
  {"frame": 24, "opacity": 1, "ease": "hold"},
  {"frame": 48, "opacity": 0, "ease": "hold"}
]
```

These snippets are fields or layer definitions for a larger project; they are not complete project files. Make sure the containing project has enough frames for every key.

### Transform composition and pivots

For an SVG point $\mathbf{r}$, pivot $\mathbf{p}$, translation $\mathbf{d}$, rotation $R(\theta)$ and scale $s$, the layer transform is

$$
\mathbf{r}'=\mathbf{d}+\mathbf{p}+sR(\theta)(\mathbf{r}-\mathbf{p}).
$$

Rotation and scaling occur about the original pivot before translation. A pivot is an SVG coordinate pair, not a fraction of the object's bounding box. For a stick figure's arm, choose its shoulder coordinates; for a wheel, choose its centre.

For a world-space layer the camera acts **after** the local object transformation:

$$
\mathbf{r}_{\mathrm{screen}}=C(n)\bigl(L(n)(\mathbf{r})\bigr).
$$

For a screen-space layer the camera is omitted. This allows speech bubbles, titles, equations and white backgrounds to remain fixed relative to the screen.

### Camera fields

The optional `camera` object accepts:

| Field | Default | Meaning |
|---|---|---|
| `pivot` | `[width / 2, height / 2]` | Common centre of camera rotation and scaling |
| `keys` | `[]` | Keyframes with `frame`, `x`, `y`, `angle`, `scale` and `ease` |

Camera translations are scene translations, so the artwork appears to move in the direction specified; they are not a physical camera position in a 3D world. A scale greater than 1 magnifies the scene; a scale below 1 shrinks it. Camera `opacity` is recognised by the shared sampler but is **not applied** by v0.2; animate each affected layer's opacity instead. Without a camera, world-space layers behave like screen-space layers.

Example: wait one second, then pan right and zoom in over the next two seconds at 12 fps. This requires at least 37 frames.

```json
"camera": {
  "pivot": [320, 180],
  "keys": [
    {"frame": 0},
    {"frame": 12},
    {"frame": 36, "x": 80, "scale": 1.4, "ease": "smooth"}
  ]
}
```

## Working with the master SVG

Start from the supplied master SVG, or create a new Inkscape document with the intended dimensions. Set a page of, for example, 1280 × 720 pixels with an SVG viewBox of `0 0 1280 720`. The plugin requires each source SVG's **viewBox to be numerically identical to `0 0 width height`**. Inkscape may choose document units and a different internal scale when you create a page from scratch: check Document Properties or the XML editor and use an appropriate template. Merely changing the page width and height may not change its coordinate system.

For the sample dimensions, the SVG root should contain:

```xml
<svg xmlns="http://www.w3.org/2000/svg"
     xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"
     width="640" height="360" viewBox="0 0 640 360">
  <g id="ball-layer" inkscape:groupmode="layer" inkscape:label="ball">
    <circle cx="295" cy="220" r="8" fill="black"/>
  </g>
</svg>
```

Inkscape's UI creates these layer attributes for you. Use the plus button in the Layers and Objects panel to create separate top-level layers for independently animated components. Layers must be named uniquely, and matching is case-sensitive. Internal object IDs do not matter for selection.

Keep related paths grouped inside each principal layer. Nested sublayers can be part of its artwork, but v0.2 cannot independently select a nested layer by name. Standard root-level SVG definitions and styles are retained when a layer is extracted; references to other isolated layers and relative links to external assets may fail. Use embedded images and self-contained artwork. Hidden top-level layer `display:none` is stripped for animation; hidden objects inside that layer retain their own settings.

For individual or hybrid sources the full SVG also needs the same viewBox and transparent background unless a background is desired. Do not crop each separate asset to its bounding box. Preserve the common design coordinate system.

### Optional: merge existing SVG assets

The companion utility `tools/svg_merge.py` can turn an existing multi-file project into a single layered SVG. Run it from the repository root:

```bash
python3 tools/svg_merge.py examples/testing_gravity.json -o master.svg
```

Alternatively pass individual filenames in bottom-to-top order:

```bash
python3 tools/svg_merge.py examples/white.svg examples/room.svg examples/ball.svg -o master.svg
```

It preserves the original artwork positions, prefixes internal IDs to reduce collisions and hides initially transparent layers from a JSON project (use `--show-all` to override). It does not apply object or camera keyframes, handles only same-canvas self-contained SVGs, and rejects embedded CSS; not every kind of internal reference is supported. Use `--force` only when you intend to overwrite the output. After merging, add the new master path as `source` in your animation JSON and remove the individual `svg` fields; the plugin then extracts layers itself.

A project can be maintained as just two source files plus any Krita output:

```text
testing_gravity/
├── Testing_Gravity_master.svg    # master artwork
├── testing_gravity_master.json   # choreography
└── Testing_Gravity.kra           # editable raster output (created in Krita)
```

To create new animations, copy these two source files, rename layers and update their keyframes. A new repository or new plugin installation is not required for each animation.

## Troubleshooting

| Symptom | What to check |
|---|---|
| Plugin absent from manager | The .desktop file must be alongside the Python package; check the actual Krita resource folder, Python support, and restart Krita. |
| Plugin enabled but no menu entry | Restart Krita completely after enabling it; look for an initialization error. |
| `wrapped C/C++ object of type Window has been deleted` | Ensure you are using v0.2's plugin.py, which fetches the current active window when invoked rather than capturing the startup wrapper. |
| Inkscape not found on PATH | Run `command -v inkscape`; check that Krita's own environment can access it. |
| Expected exactly one top-level layer | Check spelling, capitalization, duplicate layer names and nesting in Inkscape. |
| Expected viewBox error | Check that the SVG coordinate system matches the JSON width and height. |
| Keyframes must be unique, increasing and in range | Check frame indices, numbers and ordering. |
| Unknown easing | Use one of the five documented names exactly. |
| Blank or missing graphic | Check opacity, source path, layer name, viewport crop, and internal or external SVG references. |
| Wrong on-screen overlap | Check the JSON's bottom-to-top layer order; it controls rendering order. |
| Slow import | Use fewer frames/layers or lower resolution while experimenting. Raster generation and animated paint layers can consume significant disk and RAM. |

For error diagnostics, close Krita and launch it from a terminal:

```bash
krita 2>&1 | tee ~/krita_debug.log
```

Report the traceback, Krita version, operating system, Inkscape version, and a minimal JSON/SVG example if possible. Avoid including privately identifying paths or unrelated private artwork in a public issue.

## Development and releases

The plugin is intentionally small:

```text
svg-animator/
├── svg_animator.desktop         # Krita registration
├── svg_animator/
│   ├── __init__.py               # register the extension
│   ├── plugin.py                 # Krita menu, dialogs, import
│   └── engine.py                 # JSON, interpolation, SVG render
├── examples/                     # smoke test, master and multi-SVG demos
├── tests/                        # standalone regression tests
├── tools/                        # merge SVGs; build installable plugin ZIP
├── docs/images/                  # rendered README illustrations
├── .github/workflows/tests.yml    # engine CI
├── requirements.txt
├── requirements-dev.txt
├── CHANGELOG.md
├── LICENSE
└── README.md
```

The plugin is not a pip-installable Python application; Krita imports the package itself. There is deliberately no setup.py or pyproject.toml. For development, use a normal Python environment for engine tests, rather than modifying Krita's embedded Python installation.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
python -m compileall -q svg_animator tools tests
```

The standard-library tests cover tweening, holds, inheritance, validation and layer extraction. The optional raster tests use Pillow and the Inkscape executable: they verify actual ball positions and compare four sampled frames across all seven layers of the master and multi-SVG projects. Raster tests are skipped when Inkscape or Pillow is missing. The GitHub Actions workflow installs these test dependencies and runs the suite on pushes and pull requests; it does not automate the Krita GUI.

A release archive can be built with:

```bash
python3 tools/package_plugin.py
```

This writes `dist/svg_animator_v0.2.zip` with the registration file and Python package at the archive root, together with the example projects and license. An output path can be supplied using `-o`. The ZIP is suitable for manual installation; Krita's plugin importer should also accept its layout, but the importer itself has not been exercised in our automated tests.

Before releasing a change, install it in a Python-enabled Krita instance, run the smoke test, import the master Gravity example, play the timeline, inspect stacking and save a `.kra` file. Verify final video rendering separately if relevant.

## Limitations

- No native Krita tween curves are created: all generated animation frames are rasterized. Manual editing of many generated frames may be tedious.
- Changing the choreography regenerates the entire project in a new document.
- No shape morphing, skeletal animation, parent-child rigs, path animation, audio, multi-camera timeline, or built-in JSON editor in this release.
- Only uniform scale, rotation, translation and layer opacity are interpolated. Camera opacity is not applied.
- Master animation layers must be top-level Inkscape layers with unique labels. Linked resources, unusual SVG features and cross-layer references may not render faithfully.
- This is intended for short animations; memory use can be high with large resolutions, long timelines or many layers. The plugin retains rendered sequences until the import completes.
- A desktop user has verified the working Krita integration on Linux Mint with Krita 5.0.8. The packaged engine is tested separately; there is no automated across-version/platform GUI coverage.

## License

SVG Animator, its documentation and included example artwork are free software/material licensed under the **GNU General Public License, version 3 or (at your option) any later version**, SPDX identifier `GPL-3.0-or-later`. See [LICENSE](LICENSE).

The project is independent of Krita and Inkscape and is not an official extension of either project. The original applications retain their own licenses.
