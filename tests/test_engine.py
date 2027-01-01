# SPDX-License-Identifier: GPL-3.0-or-later
"""Test the engine independently of Krita's embedded Python environment."""
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"

# Import the engine without executing the Krita-specific package initializer.
spec = importlib.util.spec_from_file_location("engine", ROOT / "svg_animator/engine.py")
engine = importlib.util.module_from_spec(spec)
spec.loader.exec_module(engine)

try:
    from PIL import Image
except ImportError:
    Image = None


def at_frame(project, layer, frame):
    """Make a single-frame equivalent, using the original tweened parameters."""
    camera = dict(project.get("camera", {}))
    camera["keys"] = [dict(engine.sample(camera.get("keys", []), frame), frame=0)]
    result = dict(project, frames=1, camera=camera)
    layer = dict(layer, keys=[dict(engine.sample(layer.get("keys", []), frame), frame=0)])
    return result, layer


class InterpolationTests(unittest.TestCase):
    def test_defaults(self):
        self.assertEqual(engine.sample([], 0), engine.DEFAULT)

    def test_easing(self):
        for ease, expected in [("linear", 25), ("ease_in", 6.25),
                               ("ease_out", 43.75), ("smooth", 15.625),
                               ("hold", 0)]:
            with self.subTest(ease=ease):
                keys = [{"frame": 0}, {"frame": 4, "x": 100, "ease": ease}]
                self.assertEqual(engine.sample(keys, 1)["x"], expected)
                self.assertEqual(engine.sample(keys, 4)["x"], 100)

    def test_inheritance_and_holds(self):
        keys = [{"frame": 2, "x": 10}, {"frame": 4, "angle": 90},
                {"frame": 8, "opacity": 0, "ease": "hold"}]
        self.assertEqual(engine.sample(keys, 0)["x"], 10)
        self.assertEqual(engine.sample(keys, 3)["angle"], 45)
        self.assertEqual(engine.sample(keys, 7)["opacity"], 1)
        self.assertEqual(engine.sample(keys, 9)["opacity"], 0)
        self.assertEqual(engine.sample(keys, 9)["x"], 10)

    def test_invalid_frame_order(self):
        project = engine.load(EXAMPLES / "test.json")
        project["layers"][1]["keys"].reverse()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "invalid.json"
            path.write_text(json.dumps(project))
            with self.assertRaises(ValueError):
                engine.load(path)


class MasterTests(unittest.TestCase):
    def test_hidden_layer_extraction(self):
        root = engine.master_artwork(EXAMPLES / "Testing_Gravity_master.svg", "outro")
        layers = [e for e in root if e.get(f"{{{engine.INK}}}groupmode") == "layer"]
        self.assertEqual(len(layers), 1)
        self.assertEqual(layers[0].get(f"{{{engine.INK}}}label"), "outro")
        self.assertNotIn("display:none", layers[0].get("style", ""))
        self.assertIsNone(layers[0].get("display"))

    def test_missing_layer(self):
        with self.assertRaises(ValueError):
            engine.master_artwork(EXAMPLES / "Testing_Gravity_master.svg", "missing")

    def test_duplicate_layer(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "duplicate.svg"
            svg = f'<svg xmlns="{engine.NS}" xmlns:inkscape="{engine.INK}">' \
                  '<g inkscape:groupmode="layer" inkscape:label="ball"/>' \
                  '<g inkscape:groupmode="layer" inkscape:label="ball"/></svg>'
            path.write_text(svg)
            with self.assertRaises(ValueError):
                engine.master_artwork(path, "ball")

    def test_shared_defs(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "defs.svg"
            path.write_text(f'<svg xmlns="{engine.NS}" xmlns:inkscape="{engine.INK}">'
                            '<defs><linearGradient id="g"/></defs>'
                            '<g inkscape:groupmode="layer" inkscape:label="ball"/>'
                            '<g inkscape:groupmode="layer" inkscape:label="other"/>'
                            '</svg>')
            root = engine.master_artwork(path, "ball")
            self.assertIsNotNone(root.find(f"{{{engine.NS}}}defs"))


@unittest.skipUnless(shutil.which("inkscape") and Image is not None,
                     "Raster tests require Inkscape and Pillow")
class RasterTests(unittest.TestCase):
    def test_smoke_ball(self):
        project = engine.load(EXAMPLES / "test.json")
        with tempfile.TemporaryDirectory() as tmp:
            files = engine.render_layer(project, EXAMPLES, project["layers"][1], Path(tmp))
            for frame in (0, 6, 12):
                with Image.open(files[frame]) as image:
                    self.assertEqual(image.size, (640, 360))
                    dx = frame * 320 // 12
                    self.assertEqual(image.convert("RGBA").getbbox(),
                                     (145 + dx, 165, 175 + dx, 195))

    def test_master_matches_individual_assets(self):
        original = engine.load(EXAMPLES / "testing_gravity.json")
        master = engine.load(EXAMPLES / "testing_gravity_master.json")
        with tempfile.TemporaryDirectory() as tmp:
            for a, b in zip(original["layers"], master["layers"]):
                for frame in (0, 35, 72, 95):
                    with self.subTest(layer=a["name"], frame=frame):
                        p, la = at_frame(original, a, frame)
                        q, lb = at_frame(master, b, frame)
                        fa = engine.render_layer(p, EXAMPLES, la, Path(tmp) / "a")[0]
                        fb = engine.render_layer(q, EXAMPLES, lb, Path(tmp) / "b")[0]
                        with Image.open(fa) as ia, Image.open(fb) as ib:
                            self.assertEqual(ia.convert("RGBA").tobytes(),
                                             ib.convert("RGBA").tobytes())


if __name__ == "__main__":
    unittest.main()
